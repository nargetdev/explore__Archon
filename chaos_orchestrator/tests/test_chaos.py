import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from unittest.mock import MagicMock, patch
import main as m


def test_start_container_success():
    mock_client = MagicMock()
    mock_container = MagicMock()
    mock_client.containers.get.return_value = mock_container
    with patch.object(m, "get_docker_client", return_value=mock_client):
        result = m.start_container("stateful")
    mock_container.start.assert_called_once()
    assert "started" in result


def test_stop_container_success():
    mock_client = MagicMock()
    mock_container = MagicMock()
    mock_client.containers.get.return_value = mock_container
    with patch.object(m, "get_docker_client", return_value=mock_client):
        result = m.stop_container("calculator")
    mock_container.stop.assert_called_once()
    assert "stopped" in result


def test_start_container_not_found():
    import docker
    mock_client = MagicMock()
    mock_client.containers.get.side_effect = docker.errors.NotFound("nope")
    with patch.object(m, "get_docker_client", return_value=mock_client):
        # "stateful" IS whitelisted, so we get past the whitelist and hit NotFound
        result = m.start_container("stateful")
    assert "not found" in result


def test_start_refuses_non_whitelisted():
    """Whitelist must block the router, chaos itself, and any unknown name."""
    mock_client = MagicMock()
    with patch.object(m, "get_docker_client", return_value=mock_client):
        for forbidden in ["zenoh_router", "chaos_orchestrator", "sensitive",
                          "master_consumer", "ghost", ""]:
            result = m.start_container(forbidden)
            assert "refused" in result
            assert "whitelist" in result
    # Docker client must never be touched for a refused target
    mock_client.containers.get.assert_not_called()


def test_stop_refuses_non_whitelisted():
    mock_client = MagicMock()
    with patch.object(m, "get_docker_client", return_value=mock_client):
        for forbidden in ["zenoh_router", "chaos_orchestrator"]:
            result = m.stop_container(forbidden)
            assert "refused" in result
    mock_client.containers.get.assert_not_called()
