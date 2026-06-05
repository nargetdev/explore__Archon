import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import synthetic_temperature
import time


def test_temperature_in_range():
    for _ in range(100):
        t = synthetic_temperature()
        assert 35.0 <= t <= 85.0


def test_temperature_is_float():
    assert isinstance(synthetic_temperature(), float)


def test_epochtimenanos_monotonic():
    t1 = time.time_ns()
    time.sleep(0.001)
    t2 = time.time_ns()
    assert t2 > t1
