# Database and Sensor History API

## Overview

The platform uses Azure Database for PostgreSQL Flexible Server to store sensor measurements.

The database is named `iot_sensors` and contains a table named `sensor_readings`.

## Database Schema

The `sensor_readings` table stores measurements from all supported sensor types.

| Column | Data Type | Description |
|---|---|---|
| message_id | UUID | Unique message identifier and primary key |
| sensor_id | VARCHAR(100) | Sensor identifier |
| sensor_type | VARCHAR(30) | Sensor type |
| value | DOUBLE PRECISION | Measurement value |
| unit | VARCHAR(20) | Measurement unit |
| latitude | DOUBLE PRECISION | Sensor latitude |
| longitude | DOUBLE PRECISION | Sensor longitude |
| measured_at | TIMESTAMPTZ | Measurement timestamp |

## Indexing

An index is created for efficient sensor history queries:

```sql
CREATE INDEX IF NOT EXISTS
idx_sensor_readings_sensor_time
ON sensor_readings (sensor_id, measured_at DESC);
```

This index improves queries that filter measurements by sensor ID and sort them by measurement time.

## Data Insertion

The queue-triggered Azure Function stores processed readings in PostgreSQL.

Database insertion uses parameterized SQL queries.

Duplicate messages are ignored using the unique `message_id`:

```sql
ON CONFLICT (message_id) DO NOTHING
```

## Sensor History API

The application provides an HTTP GET endpoint for retrieving historical measurements.

**Method:** `GET`

**Route:**

```text
/api/sensors/{sensor_id}/history
```

### Query Parameters

| Parameter | Description |
|---|---|
| from | Optional beginning of the measurement period (ISO 8601) |
| to | Optional end of the measurement period (ISO 8601) |
| limit | Maximum number of returned records (1–1000, default 100) |

### Example Request

```text
GET /api/sensors/temp-001/history?from=2026-12-01T00:00:00Z&to=2026-12-18T23:59:59Z&limit=50
```

### Successful Response

```json
{
  "sensor_id": "temp-001",
  "readings": [
    {
      "message_id": "generated-uuid",
      "sensor_id": "temp-001",
      "sensor_type": "temperature",
      "value": 23.5,
      "unit": "C",
      "latitude": 49.8397,
      "longitude": 24.0297,
      "measured_at": "2026-12-18T12:00:00+00:00"
    }
  ]
}
```

Records are returned in reverse chronological order, with the newest measurements first.

### HTTP Responses

| Status | Description |
|---|---|
| 200 OK | History successfully retrieved |
| 400 Bad Request | Invalid date range or limit |
| 500 Internal Server Error | Database query failed |

## Database Configuration

The application uses the `DATABASE_URL` environment variable to connect to PostgreSQL.

The connection uses SSL when configured for Azure PostgreSQL.

Database credentials must be stored securely and must not be committed to source control.
