import zenoh
import json
import os
import time
import random

ROUTER = os.environ.get("ZENOH_ROUTER_ENDPOINT", "tcp/localhost:7447")
PUBLISH_INTERVAL_S = 2.0


def synthetic_temperature():
    """Returns a plausible CPU temp in Celsius (35-85 C range)."""
    return round(random.uniform(35.0, 85.0), 2)


def main():
    conf = zenoh.Config()
    conf.insert_json5("connect/endpoints", json.dumps([ROUTER]))
    session = zenoh.open(conf)
    pub = session.declare_publisher("archon/sensor/reading")

    try:
        while True:
            reading = {
                "temperature_c": synthetic_temperature(),
                "epochtimenanos": time.time_ns(),
            }
            pub.put(json.dumps(reading).encode())
            time.sleep(PUBLISH_INTERVAL_S)
    finally:
        session.close()


if __name__ == "__main__":
    main()
