
import json
import os
import uuid
import hmac
from datetime import datetime

import azure.functions as func
from database import (
    initialize_database,
    insert_reading,
    get_sensor_history
)


app = func.FunctionApp()

QUEUE_NAME = "sensor-messages"


def validate_message(data):
    required = [
        "sensor_id",
        "sensor_type",
        "value",
        "unit",
        "location",
        "measured_at"
    ]

    if not isinstance(data, dict):
        return False

    if not all(field in data for field in required):
        return False

    if data["sensor_type"] not in (
        "temperature",
        "humidity",
        "light"
    ):
        return False

    if not isinstance(data["sensor_id"], str) or not data["sensor_id"]:
        return False

    if isinstance(data["value"], bool) or not isinstance(
        data["value"], (int, float)
    ):
        return False

    if not isinstance(data["unit"], str) or not data["unit"]:
        return False

    location = data["location"]

    if not isinstance(location, dict):
        return False

    for coordinate in ("lat", "lon"):
        value = location.get(coordinate)

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False

    try:
        measured_at = datetime.fromisoformat(
            data["measured_at"].replace("Z", "+00:00")
        )

        if measured_at.tzinfo is None:
            return False

    except (ValueError, AttributeError):
        return False

    return True


@app.route(
    route="ingest",
    methods=["POST"],
    auth_level=func.AuthLevel.ANONYMOUS
)
@app.service_bus_queue_output(
    arg_name="message",
    queue_name=QUEUE_NAME,
    connection="ServiceBusConnection"
)
def ingest(
    req: func.HttpRequest,
    message: func.Out[str]
) -> func.HttpResponse:

    expected_key = os.getenv("SENSOR_API_KEY", "")
    received_key = req.headers.get("x-api-key", "")

    if not expected_key or not hmac.compare_digest(
        received_key, expected_key
    ):
        return func.HttpResponse(
            json.dumps({"error": "Unauthorized"}),
            status_code=401,
            mimetype="application/json"
        )

    try:
        data = req.get_json()
    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Invalid JSON"}),
            status_code=400,
            mimetype="application/json"
        )

    if not validate_message(data):
        return func.HttpResponse(
            json.dumps({"error": "Invalid sensor message"}),
            status_code=400,
            mimetype="application/json"
        )

    message_id = str(uuid.uuid4())
    data["message_id"] = message_id

    message.set(json.dumps(data))

    return func.HttpResponse(
        json.dumps({
            "status": "accepted",
            "message_id": message_id
        }),
        status_code=202,
        mimetype="application/json"
    )
@app.service_bus_queue_trigger(
    arg_name="msg",
    queue_name=QUEUE_NAME,
    connection="ServiceBusConnection"
)
def process_sensor_message(msg: func.ServiceBusMessage):
    try:
        data = json.loads(msg.get_body().decode("utf-8"))

        sensor_type = data["sensor_type"]
        sensor_id = data["sensor_id"]
        value = data["value"]
        unit = data["unit"]

        if sensor_type == "temperature":
            result = f"Temperature measured: {value} {unit}"

        elif sensor_type == "humidity":
            result = f"Humidity measured: {value} {unit}"

        elif sensor_type == "light":
            result = f"Light level measured: {value} {unit}"

        else:
            raise ValueError("Unsupported sensor type")
        print(f"[PROCESSED] {sensor_id}: {result}")

        initialize_database()
        insert_reading(data)

        print(f"[DATABASE] Saved reading from {sensor_id}")
    except Exception as error:
        print(f"[PROCESSING ERROR] {error}")
        raise

@app.route(
    route="sensors/{sensor_id}/history",
    methods=["GET"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def sensor_history(
    req: func.HttpRequest
) -> func.HttpResponse:

    sensor_id = req.route_params.get("sensor_id")
    date_from = req.params.get("from")
    date_to = req.params.get("to")

    try:
        limit = int(req.params.get("limit", "100"))

        if limit < 1 or limit > 1000:
            raise ValueError("Limit must be between 1 and 1000")

        for date_value in (date_from, date_to):
            if date_value:
                parsed = datetime.fromisoformat(
                    date_value.replace("Z", "+00:00")
                )

                if parsed.tzinfo is None:
                    raise ValueError("Dates must include timezone")

        if date_from and date_to:
            if datetime.fromisoformat(
                date_from.replace("Z", "+00:00")
            ) > datetime.fromisoformat(
                date_to.replace("Z", "+00:00")
            ):
                raise ValueError("Invalid date range")

    except ValueError as error:
        return func.HttpResponse(
            json.dumps({"error": str(error)}),
            status_code=400,
            mimetype="application/json"
        )

    try:
        rows = get_sensor_history(
            sensor_id,
            date_from,
            date_to,
            limit
        )

        return func.HttpResponse(
            json.dumps({"sensor_id": sensor_id, "readings": rows}),
            status_code=200,
            mimetype="application/json"
        )

    except Exception:
        return func.HttpResponse(
            json.dumps({"error": "Database query failed"}),
            status_code=500,
            mimetype="application/json"
        )
