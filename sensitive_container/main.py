import zenoh
import json
import os
import time

ROUTER = os.environ.get("ZENOH_ROUTER_ENDPOINT", "tcp/localhost:7447")
THRESHOLD_HZ = 1.0


def reaction(heartbeat_s: float) -> str:
    rate_hz = 1.0 / heartbeat_s if heartbeat_s > 0 else float("inf")
    if rate_hz > THRESHOLD_HZ:
        return f"WAAAAAAHhhhhhhhaahabahhha waaaa {rate_hz:.3f}Hz"
    else:
        return f"YUMMMMM {rate_hz:.3f}Hz"


def main():
    conf = zenoh.Config()
    conf.insert_json5("connect/endpoints", json.dumps([ROUTER]))
    session = zenoh.open(conf)

    def on_heartbeat(sample):
        data = json.loads(sample.payload.to_bytes())
        heartbeat_s = data.get("heartbeat_s", 2.0)
        print(reaction(heartbeat_s), flush=True)

    sub = session.declare_subscriber("archon/heartbeat", on_heartbeat)

    try:
        while True:
            time.sleep(1)
    finally:
        session.close()


if __name__ == "__main__":
    main()
