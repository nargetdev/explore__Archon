import zenoh
import json
import time
import pytest

ROUTER = "tcp/localhost:7447"


def open_session():
    conf = zenoh.Config()
    conf.insert_json5("connect/endpoints", json.dumps([ROUTER]))
    return zenoh.open(conf)


@pytest.mark.integration
def test_heartbeat_published(compose_stack):
    """stateful_container should publish to archon/heartbeat within 5 seconds."""
    received = []
    session = open_session()

    def on_heartbeat(sample):
        received.append(json.loads(sample.payload.to_bytes()))

    sub = session.declare_subscriber("archon/heartbeat", on_heartbeat)
    time.sleep(5)
    session.close()
    assert len(received) > 0
    assert "ts" in received[0]
    assert "heartbeat_s" in received[0]


@pytest.mark.integration
def test_multiply_rpc(compose_stack):
    """calculator_container should reply to multiply queries."""
    session = open_session()
    replies = list(session.get(
        "archon/calculator/multiply",
        payload=json.dumps({"A": 6, "B": 7}).encode(),
        timeout=5.0,
    ))
    session.close()
    assert len(replies) > 0
    data = json.loads(replies[0].ok.payload.to_bytes())
    assert data["result"] == 42


@pytest.mark.integration
def test_sensor_publishes(compose_stack):
    """sensor_container should publish temperature readings."""
    received = []
    session = open_session()

    def on_sensor(sample):
        received.append(json.loads(sample.payload.to_bytes()))

    sub = session.declare_subscriber("archon/sensor/reading", on_sensor)
    time.sleep(5)
    session.close()
    assert len(received) > 0
    assert "temperature_c" in received[0]
    assert "epochtimenanos" in received[0]


@pytest.mark.integration
def test_set_heartbeat_config(compose_stack):
    """Setting heartbeat via archon/stateful/config should change published rate."""
    session = open_session()

    pub = session.declare_publisher("archon/stateful/config")
    pub.put(json.dumps({"heartbeat_s": 0.5}).encode())
    pub.undeclare()

    received = []

    def on_hb(sample):
        received.append(json.loads(sample.payload.to_bytes()))

    sub = session.declare_subscriber("archon/heartbeat", on_hb)
    time.sleep(3)
    session.close()

    assert any(r["heartbeat_s"] == 0.5 for r in received)
