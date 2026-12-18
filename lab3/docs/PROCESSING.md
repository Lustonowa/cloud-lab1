# Sensor Message Processing

## Overview

The processing component consumes sensor messages from the Azure Service Bus queue named `sensor-messages`.

It is implemented as an Azure Functions Service Bus Queue Trigger.

## Message Flow

1. A sensor message is received from the Service Bus queue.
2. The function decodes the message body.
3. The JSON payload is parsed.
4. The sensor type and measurement data are extracted.
5. The function performs sensor-specific processing.
6. The measurement is stored in PostgreSQL.

## Supported Sensor Types

The function supports three sensor types.

| Sensor Type | Processing |
|---|---|
| temperature | Produces a temperature measurement result |
| humidity | Produces a humidity measurement result |
| light | Produces a light-level measurement result |

Example processing messages:

```text
[PROCESSED] temp-001: Temperature measured: 23.5 C
[PROCESSED] humidity-001: Humidity measured: 55.0 %
[PROCESSED] light-001: Light level measured: 450.0 lux
```

## Database Storage

After processing, the function initializes the database schema if necessary and inserts the sensor reading.

Each message contains a unique `message_id`.

The database uses this identifier as its primary key.

Duplicate message deliveries are handled using:

```sql
ON CONFLICT (message_id) DO NOTHING
```

This prevents the same message from creating multiple database records.

## Error Handling

If message parsing, processing, or database storage fails:

- An error is written to the function logs.
- The exception is raised again.
- Azure Functions can apply the configured Service Bus retry and dead-letter behavior.

## Local Configuration

The following settings are required:

- `AzureWebJobsStorage`
- `FUNCTIONS_WORKER_RUNTIME`
- `ServiceBusConnection`
- `DATABASE_URL`

The Service Bus connection must point to a namespace containing the `sensor-messages` queue.

The database connection must point to the PostgreSQL database used by the application.

## Monitoring

The function writes processing results and errors to its logs.

Example:

```text
[PROCESSED] temp-001: Temperature measured: 23.5 C
[DATABASE] Saved reading from temp-001
```
