import json
import random
import time
import threading
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.json"

with CONFIG_PATH.open("r", encoding="utf-8-sig") as file:
    config = json.load(file)

import os

receiver_url = os.getenv("RECEIVER_URL", config["receiver_url"])
api_key = os.getenv("API_KEY", config["api_key"])

stats = {
    "sent": 0,
    "errors": 0
}

lock = threading.Lock()
stop_event = threading.Event()


def generate_message(sensor):
    return {
        "sensor_id": sensor["sensor_id"],
        "sensor_type": sensor["sensor_type"],
        "value": round(
            random.uniform(sensor["min_value"], sensor["max_value"]), 2
        ),
        "unit": sensor["unit"],
        "location": sensor["location"],
        "measured_at": datetime.now(timezone.utc).isoformat()
    }


def send_message(sensor):
    message = generate_message(sensor)
    payload = json.dumps(message).encode("utf-8")

    request = urllib.request.Request(
        receiver_url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            if response.status in (200, 202):
                with lock:
                    stats["sent"] += 1
            else:
                with lock:
                    stats["errors"] += 1
                print(f"[ERROR] {sensor['sensor_id']}: HTTP {response.status}")

    except (urllib.error.URLError, TimeoutError, OSError) as error:
        with lock:
            stats["errors"] += 1
        print(f"[ERROR] {sensor['sensor_id']}: {error}")


def sensor_worker(sensor):
    interval = sensor["interval_ms"] / 1000

    while not stop_event.is_set():
        started = time.monotonic()
        send_message(sensor)

        elapsed = time.monotonic() - started
        stop_event.wait(max(0, interval - elapsed))


def main():
    print("IoT Sensor Emulator started")
    print(f"Receiver: {receiver_url}")

    threads = []

    for sensor in config["sensors"]:
        thread = threading.Thread(
            target=sensor_worker,
            args=(sensor,),
            daemon=True
        )
        thread.start()
        threads.append(thread)
        print(
            f"Started {sensor['sensor_id']} "
            f"({sensor['sensor_type']}), "
            f"interval={sensor['interval_ms']} ms"
        )

    try:
        while True:
            time.sleep(5)
            with lock:
                print(
                    f"[STATS] Sent: {stats['sent']} | "
                    f"Errors: {stats['errors']}"
                )

    except KeyboardInterrupt:
        print("\nStopping emulator...")
        stop_event.set()

        for thread in threads:
            thread.join(timeout=2)

        with lock:
            print(
                f"Final statistics: "
                f"Sent: {stats['sent']} | Errors: {stats['errors']}"
            )


if __name__ == "__main__":
    main()
