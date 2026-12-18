# IoT Sensor Emulator

## Description

The emulator simulates three IoT sensors:
- Temperature sensor (`temperature`, °C)
- Humidity sensor (`humidity`, %)
- Light sensor (`light`, lux)

Each sensor periodically generates JSON messages containing:
- `sensor_id`
- `sensor_type`
- `value`
- `unit`
- `location` (`lat`, `lon`)
- `measured_at` (UTC timestamp)

## Configuration

Sensor settings are stored in `config.json`.

The configuration defines:
- Receiver URL
- API key
- Sensor IDs and types
- Measurement intervals
- Minimum and maximum values
- Sensor locations

## Run locally

Start the receiver in a separate terminal, then run:

```bash
python emulator.py
```

## Run with Docker

Build the image from the project root:

```bash
docker build -t lab3-iot-emulator ./lab3/emulator
```

Run the container:

```bash
docker run --rm \
  -e RECEIVER_URL=http://host.docker.internal:8080/ingest \
  -e API_KEY=local-dev-key-change-me \
  lab3-iot-emulator
```

## Stop

Press `Ctrl+C` to stop the emulator.

The emulator displays statistics about successfully sent messages and errors.
