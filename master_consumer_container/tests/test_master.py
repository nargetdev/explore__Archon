import json
import os
import sys
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import main as m


def test_open_session_uses_router_env(monkeypatch):
    monkeypatch.setenv("ZENOH_ROUTER_ENDPOINT", "tcp/myrouter:7447")
    with patch("zenoh.open") as mock_open, patch("zenoh.Config") as mock_conf:
        mock_conf.return_value = MagicMock()
        m.open_session()
        mock_open.assert_called_once()


def test_do_multiply_parses_result():
    mock_session = MagicMock()
    mock_reply = MagicMock()
    mock_reply.ok.payload.to_bytes.return_value = json.dumps({"result": 12}).encode()
    mock_session.get.return_value = [mock_reply]
    with patch("builtins.print"):
        m.do_multiply(mock_session, 3, 4)
    mock_session.get.assert_called_once()


def test_do_set_heartbeat_publishes():
    mock_session = MagicMock()
    mock_pub = MagicMock()
    mock_session.declare_publisher.return_value = mock_pub
    with patch("builtins.print"):
        m.do_set_heartbeat(mock_session, 0.5)
    mock_session.declare_publisher.assert_called_once_with("archon/stateful/config")
    mock_pub.put.assert_called_once()
    sent_payload = mock_pub.put.call_args[0][0]
    assert json.loads(sent_payload) == {"heartbeat_s": 0.5}
    mock_pub.undeclare.assert_called_once()


def test_do_chaos_sends_action():
    mock_session = MagicMock()
    mock_reply = MagicMock()
    mock_reply.ok.payload.to_bytes.return_value = json.dumps(
        {"result": "started archon-stateful_container-1"}
    ).encode()
    mock_session.get.return_value = [mock_reply]
    with patch("builtins.print"):
        m.do_chaos(mock_session, "start", "stateful")
    mock_session.get.assert_called_once()
    kwargs = mock_session.get.call_args.kwargs
    assert json.loads(kwargs["payload"]) == {
        "action": "start",
        "container": "stateful",
    }
