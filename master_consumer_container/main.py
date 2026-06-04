import zenoh
import json
import os

ROUTER = os.environ.get("ZENOH_ROUTER_ENDPOINT", "tcp/localhost:7447")


def open_session():
    conf = zenoh.Config()
    conf.insert_json5("connect/endpoints", json.dumps([ROUTER]))
    return zenoh.open(conf)


def subscribe_all(session):
    def on_any(sample):
        key = str(sample.key_expr)
        payload = sample.payload.to_bytes().decode(errors="replace")
        print(f"[SUB] {key}: {payload}", flush=True)

    return session.declare_subscriber("archon/**", on_any)


def do_multiply(session, A, B):
    replies = session.get(
        "archon/calculator/multiply",
        payload=json.dumps({"A": A, "B": B}).encode(),
        timeout=5.0,
    )
    for reply in replies:
        if reply.ok:
            data = json.loads(reply.ok.payload.to_bytes())
            print(f"[multiply] {A} x {B} = {data['result']}", flush=True)
        else:
            print(f"[multiply] error: {reply.err.payload.to_bytes()}", flush=True)


def do_set_heartbeat(session, seconds):
    pub = session.declare_publisher("archon/stateful/config")
    pub.put(json.dumps({"heartbeat_s": seconds}).encode())
    pub.undeclare()
    print(f"[config] heartbeat set to {seconds}s", flush=True)


def do_chaos(session, action, container):
    replies = session.get(
        "archon/chaos/control",
        payload=json.dumps({"action": action, "container": container}).encode(),
        timeout=5.0,
    )
    for reply in replies:
        if reply.ok:
            data = json.loads(reply.ok.payload.to_bytes())
            print(f"[chaos] {data['result']}", flush=True)
        else:
            print(f"[chaos] error: {reply.err.payload.to_bytes()}", flush=True)


def repl(session):
    print(
        "master_consumer ready. Commands: "
        "multiply <A> <B> | set_heartbeat <s> | "
        "chaos <start|stop> <container> | quit",
        flush=True,
    )
    while True:
        try:
            line = input("> ").strip()
        except EOFError:
            break
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        if cmd == "quit":
            break
        elif cmd == "multiply" and len(parts) == 3:
            do_multiply(session, float(parts[1]), float(parts[2]))
        elif cmd == "set_heartbeat" and len(parts) == 2:
            do_set_heartbeat(session, float(parts[1]))
        elif cmd == "chaos" and len(parts) == 3:
            do_chaos(session, parts[1], parts[2])
        else:
            print("unknown command", flush=True)


def main():
    session = open_session()
    subscribe_all(session)
    try:
        repl(session)
    finally:
        session.close()


if __name__ == "__main__":
    main()
