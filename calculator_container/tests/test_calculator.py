import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import multiply


def test_multiply_positive():
    assert multiply(3, 4) == 12


def test_multiply_zero():
    assert multiply(0, 100) == 0


def test_multiply_negative():
    assert multiply(-2, 5) == -10


def test_multiply_floats():
    assert abs(multiply(2.5, 4.0) - 10.0) < 1e-9
