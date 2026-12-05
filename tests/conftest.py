"""Shared by the tests: where the data is, and the first draft's results."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="session")
def data_dir() -> Path:
    return ROOT / "data"


@pytest.fixture(scope="session")
def golden() -> dict:
    """The first draft's results, which this draft must reproduce. Money is in cents."""
    return json.loads((ROOT / "tests/golden/first_draft.json").read_text())
