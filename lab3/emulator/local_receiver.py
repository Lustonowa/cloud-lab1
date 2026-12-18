import json
import uuid
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.json"

with CONFIG_PATH.open("r", encoding="utf-8-sig") as file:
    config = json.load(file)

API_KEY = config["api_key"]

REQUIRED_FIELDS = {
    "sensor_id",
    "sensor_type",
    "value",
    "unit",
    "location",
    "measured_at"
}


class IngestHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        if self.path != "/ingest":
            self.send_error(404, "Endpoint not found")
            return

        if self.headers.get("x-api-key") != API_KEY:
            self.send_json(401, {"error": "Invalid API key"})
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))

            if not isinstance(data, dict):
                raise ValueError("JSON must be an object")

            missing = REQUIRED_FIELDS - data.keys()

            if missing:
                raise ValueError(f"Missing fields: {', '.join(sorted(missing))}")

            if not isinstance(data["location"], dict):
                raise ValueError("Location must be an object")

            if not {"lat", "lon"}.issubset(data["location"]):
                raise ValueError("Location must contain lat and lon")

            message_id = str(uuid.uuid4())

            print(
                f"[RECEIVED] {data['sensor_id']} | "
                f"{data['sensor_type']} | "
                f"{data['value']} {data['unit']} | "
                f"ID: {message_id}"
            )

            self.send_json(202, {
                "status": "accepted",
                "message_id": message_id
            })

        except (ValueError, json.JSONDecodeError) as error:
            self.send_json(400, {"error": str(error)})

    def send_json(self, status, data):
        response = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, format, *args):
        print(f"[HTTP] {format % args}")


server = HTTPServer(("127.0.0.1", 8080), IngestHandler)

print("Local IoT receiver started at http://127.0.0.1:8080")
print("Waiting for sensor messages...")

try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nReceiver stopped")
    server.server_close()
