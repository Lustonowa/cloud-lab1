
import os
import psycopg
from psycopg.rows import dict_row


def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    return psycopg.connect(database_url, row_factory=dict_row)


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sensor_readings (
                message_id UUID PRIMARY KEY,
                sensor_id VARCHAR(100) NOT NULL,
                sensor_type VARCHAR(30) NOT NULL,
                value DOUBLE PRECISION NOT NULL,
                unit VARCHAR(20) NOT NULL,
                latitude DOUBLE PRECISION NOT NULL,
                longitude DOUBLE PRECISION NOT NULL,
                measured_at TIMESTAMPTZ NOT NULL
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_sensor_readings_sensor_time
            ON sensor_readings (sensor_id, measured_at DESC)
        """)


def insert_reading(data):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO sensor_readings (
                message_id,
                sensor_id,
                sensor_type,
                value,
                unit,
                latitude,
                longitude,
                measured_at
            )
            VALUES (
                %(message_id)s,
                %(sensor_id)s,
                %(sensor_type)s,
                %(value)s,
                %(unit)s,
                %(latitude)s,
                %(longitude)s,
                %(measured_at)s
            )
            ON CONFLICT (message_id) DO NOTHING
        """, {
            "message_id": data["message_id"],
            "sensor_id": data["sensor_id"],
            "sensor_type": data["sensor_type"],
            "value": data["value"],
            "unit": data["unit"],
            "latitude": data["location"]["lat"],
            "longitude": data["location"]["lon"],
            "measured_at": data["measured_at"]
        })


def get_sensor_history(sensor_id, date_from=None, date_to=None, limit=100):
    conditions = ["sensor_id = %(sensor_id)s"]

    parameters = {
        "sensor_id": sensor_id,
        "limit": limit
    }

    if date_from:
        conditions.append("measured_at >= %(date_from)s")
        parameters["date_from"] = date_from

    if date_to:
        conditions.append("measured_at <= %(date_to)s")
        parameters["date_to"] = date_to

    query = f"""
        SELECT
            message_id,
            sensor_id,
            sensor_type,
            value,
            unit,
            latitude,
            longitude,
            measured_at
        FROM sensor_readings
        WHERE {" AND ".join(conditions)}
        ORDER BY measured_at DESC
        LIMIT %(limit)s
    """

    with get_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()

    for row in rows:
        row["message_id"] = str(row["message_id"])
        row["measured_at"] = row["measured_at"].isoformat()

    return rows
