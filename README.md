# bme680-exporter

Prometheus exporter for the BME680 environmental sensor (temperature, humidity, pressure, gas resistance) over I2C.

Assumes PIN configuration (ref: https://pinout.xyz):

- 1: RED
- 3: BLUE
- 5: YELLOW
- 6: BLACK

## Prerequisites

- I2C enabled on the host (`raspi-config` or `dtparam=i2c_arm=on` in `/boot/firmware/config.txt`)
- Sensor wired to I2C bus 1 (SDA/SCL on GPIO 2/3)
- Verify with `i2cdetect -y 1` — the sensor appears at `0x76` or `0x77`

## Metrics

| Metric | Description |
|---|---|
| `env_temperature_celsius` | Ambient temperature (°C) |
| `env_humidity_percent` | Relative humidity (%) |
| `env_pressure_hpa` | Barometric pressure (hPa) |
| `env_gas_resistance_ohms` | Gas resistance (Ω) — higher is generally correlated with cleaner air |

## Configuration

| Variable | Default | Description |
|---|---|---|
| `BME680_I2C_ADDRESS` | `0x77` | I2C address (`0x76` or `0x77` depending on SDO pin) |
| `EXPORTER_PORT` | `9101` | Port to expose metrics on |
| `POLL_INTERVAL_SECONDS` | `15` | How often to read the sensor |

## Docker Compose

```yaml
services:
  bme680-exporter:
    build:
      context: ../bme680-exporter
      dockerfile: ./Dockerfile
    devices:
      - /dev/i2c-1:/dev/i2c-1
    privileged: true
    ports:
      - 9101:9101
    restart: unless-stopped
    # environment:
    #   BME680_I2C_ADDRESS: "0x76"  # uncomment if sensor is at 0x76
    #   POLL_INTERVAL_SECONDS: "30"
```

## Prometheus scrape config

```yaml
- job_name: 'bme680-exporter'
  scrape_interval: 15s
  static_configs:
    - targets:
        - <host>:9101
```
