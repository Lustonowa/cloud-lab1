# Data Ingestion — HTTP API

## Overview

The ingestion component receives sensor measurements through an HTTP POST endpoint.

Before accepting a message, the function verifies the API key and validates the JSON payload. Valid messages are forwarded to an Azure Service Bus queue named `sensor-messages`.

## Endpoint

**Method:** `POST`

**Route:** `/api/ingest`

**Content-Type:** `application/json`

**Authentication header:**

```text
x-api-key: YOUR_SENSOR_API_KEY
```

## Request Body

Example sensor measurement:

```json
{
  "sensor_id": "temp-001",
  "sensor_type": "temperature",
  "value": 23.5,
  "unit": "C",
  "location": {
    "lat": 49.8397,
    "lon": 24.0297
  },
  "measured_at": "2026-12-18T12:00:00Z"
}
```

## Validation

The ingestion function checks:

- Presence of all required fields.
- Supported sensor types: `temperature`, `humidity`, and `light`.
- Non-empty sensor identifier and unit.
- Numeric measurement value.
- Numeric latitude and longitude.
- ISO 8601 measurement timestamp containing a timezone.
- Correct API key supplied in the `x-api-key` header.

## Responses

| HTTP Status | Description |
|---|---|
| 202 Accepted | Message successfully accepted for queue delivery |
| 400 Bad Request | Invalid JSON or message structure |
| 401 Unauthorized | Missing or incorrect API key |
| 500 Internal Server Error | Message delivery or internal processing error |

Successful response example:

```json
{
  "status": "accepted",
  "message_id": "generated-uuid"
}
```

## Azure Service Bus

After validation, the function:

1. Generates a unique message ID.
2. Adds the ID to the sensor message.
3. Serializes the message into JSON.
4. Sends it to the `sensor-messages` queue using an Azure Service Bus output binding.

The queue separates HTTP ingestion from background processing.

## Local Configuration

The local Functions configuration is stored in `local.settings.json`.

Required settings:

- `AzureWebJobsStorage`
- `FUNCTIONS_WORKER_RUNTIME`
- `ServiceBusConnection`
- `SENSOR_API_KEY`

Do not commit `local.settings.json` because it may contain secrets.

## Local Testing

Start the Azure Functions host:

```powershell
func start
```

Send a POST request to:

```text
http://localhost:7071/api/ingest
```

The request must include a valid API key and a correctly formatted JSON body.

A successful end-to-end ingestion test requires a working Service Bus connection.
