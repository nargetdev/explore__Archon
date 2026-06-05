import pytest
import subprocess
import time
import os

COMPOSE_FILE = os.path.join(os.path.dirname(__file__), "..", "..", "docker-compose.yml")


@pytest.fixture(scope="session")
def compose_stack():
    """Start compose stack, yield, then tear down."""
    subprocess.run(
        ["docker", "compose", "-f", COMPOSE_FILE, "up", "-d", "--build"],
        check=True,
    )
    time.sleep(10)
    yield
    subprocess.run(
        ["docker", "compose", "-f", COMPOSE_FILE, "down", "-v"],
        check=True,
    )
