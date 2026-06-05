import zenoh
import json
import os
import time
import docker

ROUTER = os.environ.get("ZENOH_ROUTER_ENDPOINT", "tcp/localhost:7447")
COMPOSE_PROJECT = os.environ.get("COMPOSE_PROJECT_NAME", "archon")

# Whitelist: only these logical names are allowed targets.
# Any other name (including zenoh_router, chaos_orchestrator, sensitive,
# master_consumer) is refused — chaos cannot brick the network or itself.
MANAGED_CONTAINERS = {
    "stateful": f"{COMPOSE_PROJECT}-stateful_container-1",
    "calculator": f"{COMPOSE_PROJECT}-calculator_container-1",
    "sensor": f"{COMPOSE_PROJECT}-sensor_container-1",
}


def get_docker_client():
    return docker.from_env()


def resolve_target(name: str) -> str | None:
    """Return the full container name if whitelisted, else None."""
    return MANAGED_CONTAINERS.get(name)


def start_container(name: str) -> str:
    full_name = resolve_target(name)
    if full_name is None:
        return f"refused: {name!r} is not in the chaos whitelist {sorted(MANAGED_CONTAINERS)}"
    client = get_docker_client()
    try:
        container = client.containers.get(full_name)
        container.start()
        return f"started {full_name}"
    except docker.errors.NotFound:
        return f"container {full_name} not found"


def stop_container(name: str) -> str:
    full_name = resolve_target(name)
    if full_name is None:
        return f"refused: {name!r} is not in the chaos whitelist {sorted(MANAGED_CONTAINERS)}"
    client = get_docker_client()
    try:
        container = client.containers.get(full_name)
        container.stop()
        return f"stopped {full_name}"
    except docker.errors.NotFound:
        return f"container {full_name} not found"


def main():
    conf = zenoh.Config()
    conf.insert_json5("connect/endpoints", json.dumps([ROUTER]))
    session = zenoh.open(conf)

    def on_control(query):
        try:
            params = json.loads(query.payload.to_bytes())
            action = params.get("action")
            container = params.get("container")
            if action == "start":
                result = start_container(container)
            elif action == "stop":
                result = stop_container(container)
            else:
                result = f"unknown action: {action}"
            query.reply(query.key_expr, json.dumps({"result": result}).encode())
        except Exception as e:
            query.reply_err(str(e).encode())

    queryable = session.declare_queryable("archon/chaos/control", on_control)
    print("chaos_orchestrator ready", flush=True)

    try:
        while True:
            time.sleep(1)
    finally:
        session.close()


if __name__ == "__main__":
    main()
