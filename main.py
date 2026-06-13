"""BME680 Environmental Sensor Prometheus Exporter.

Reads temperature, humidity, barometric pressure, and gas resistance
from a Waveshare BME680 sensor over I2C and exposes them as Prometheus metrics.
"""

import logging
import os
import time

import bme680
from prometheus_client import Gauge, start_http_server

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger(__name__)

# Configuration via environment variables
PORT = int(os.environ.get("EXPORTER_PORT", "9101"))
I2C_ADDRESS = int(os.environ.get("BME680_I2C_ADDRESS", "0x77"), 16)
POLL_INTERVAL = int(os.environ.get("POLL_INTERVAL_SECONDS", "15"))

# Prometheus metrics
temperature = Gauge(
    "env_temperature_celsius",
    "Ambient temperature in degrees Celsius",
)
humidity = Gauge(
    "env_humidity_percent",
    "Relative humidity as a percentage",
)
pressure = Gauge(
    "env_pressure_hpa",
    "Barometric pressure in hectopascals",
)
gas_resistance = Gauge(
    "env_gas_resistance_ohms",
    "Gas sensor resistance in Ohms (higher = cleaner air)",
)


def init_sensor():
    sensor = bme680.BME680(I2C_ADDRESS)
    sensor.set_humidity_oversample(bme680.OS_2X)
    sensor.set_pressure_oversample(bme680.OS_4X)
    sensor.set_temperature_oversample(bme680.OS_8X)
    sensor.set_filter(bme680.FILTER_SIZE_3)
    sensor.set_gas_status(bme680.ENABLE_GAS_MEAS)
    sensor.set_gas_heater_temperature(320)
    sensor.set_gas_heater_duration(150)
    sensor.select_gas_heater_profile(0)
    return sensor


def main():
    log.info("Initializing BME680 sensor at I2C address 0x%02x", I2C_ADDRESS)
    sensor = init_sensor()

    log.info("Starting HTTP server on port %d", PORT)
    start_http_server(PORT)

    log.info("Polling sensor every %d seconds", POLL_INTERVAL)
    while True:
        try:
            if sensor.get_sensor_data():
                temperature.set(round(sensor.data.temperature, 2))
                humidity.set(round(sensor.data.humidity, 2))
                pressure.set(round(sensor.data.pressure, 2))
                if sensor.data.heat_stable:
                    gas_resistance.set(round(sensor.data.gas_resistance, 2))
            else:
                log.warning("Failed to read sensor data")
        except Exception:
            log.exception("Error reading sensor")

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    main()
