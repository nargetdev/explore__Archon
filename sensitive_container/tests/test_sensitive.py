import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import reaction


def test_fast_heartbeat_complains():
    msg = reaction(0.5)
    assert "WAAA" in msg
    assert "2.000Hz" in msg


def test_slow_heartbeat_happy():
    msg = reaction(2.0)
    assert "YUMMMMM" in msg
    assert "0.500Hz" in msg


def test_exactly_1hz_is_happy():
    msg = reaction(1.0)
    assert "YUMMMMM" in msg


def test_very_fast_heartbeat():
    msg = reaction(0.1)
    assert "WAAA" in msg
