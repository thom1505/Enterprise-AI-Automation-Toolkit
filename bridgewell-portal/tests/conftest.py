import pytest
from portal.config import Settings

ORIGIN = "https://portal.example.test"
ISSUER = "https://identity.example.test"

@pytest.fixture
def settings(tmp_path):
    return Settings(ORIGIN, "s" * 48, ISSUER, "test-client", "test-secret",
                    frozenset({"staff-1"}), tmp_path)

