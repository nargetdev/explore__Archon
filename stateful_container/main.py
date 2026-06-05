import zenoh
import json
import os
import time

STATE_FILE = "/data/state.json"
DEFAULT_STATE = {"heartbeat_s": 2.0}
ROUTER = os.environ.get("ZENOH_ROUTER_ENDPOINT", "tcp/localhost:7447")


def load_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_STATE.copy()


def save_state(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)


def main():
    state = load_state()
    save_state(state)

    conf = zenoh.Config()
    conf.insert_json5("connect/endpoints", json.dumps([ROUTER]))
    session = zenoh.open(conf)

    pub = session.declare_publisher("archon/heartbeat")

    def on_config(sample):
        update = json.loads(sample.payload.to_bytes())
        if "heartbeat_s" in update:
            state["heartbeat_s"] = float(update["heartbeat_s"])
            save_state(state)

    sub = session.declare_subscriber("archon/stateful/config", on_config)

    try:
        while True:
            payload = json.dumps({
                "ts": time.time(),
                "heartbeat_s": state["heartbeat_s"],
            }).encode()
            pub.put(payload)
            time.sleep(state["heartbeat_s"])
    finally:
        session.close()


if __name__ == "__main__":
    main()
