import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def test_load_state_defaults_when_missing(tmp_path):
    state_file = str(tmp_path / "state.json")
    import main as m
    orig = m.STATE_FILE
    m.STATE_FILE = state_file
    try:
        result = m.load_state()
        assert result == {"heartbeat_s": 2.0}
    finally:
        m.STATE_FILE = orig


def test_save_and_load_round_trip(tmp_path):
    state_file = str(tmp_path / "state.json")
    import main as m
    orig = m.STATE_FILE
    m.STATE_FILE = state_file
    try:
        state = {"heartbeat_s": 5.0}
        m.save_state(state)
        result = m.load_state()
        assert result == state
    finally:
        m.STATE_FILE = orig


def test_load_state_handles_corrupt_json(tmp_path):
    state_file = str(tmp_path / "state.json")
    with open(state_file, "w") as f:
        f.write("NOT JSON")
    import main as m
    orig = m.STATE_FILE
    m.STATE_FILE = state_file
    try:
        result = m.load_state()
        assert result == {"heartbeat_s": 2.0}
    finally:
        m.STATE_FILE = orig
