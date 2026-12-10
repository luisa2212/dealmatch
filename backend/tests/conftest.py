from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = REPO_ROOT / "backend"


@pytest.fixture
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture
def backend_root() -> Path:
    return BACKEND_ROOT
