"""Test setup: offline hashing embedder, in-memory Qdrant, temp docs folder.
Must run before the app starts, so env vars are set at import time."""
import os
import tempfile

os.environ["EMBEDDING_BACKEND"] = "fake"
os.environ["API_KEY"] = "test-key"
os.environ["DOCS_DIR"] = tempfile.mkdtemp()
os.environ.pop("QDRANT_URL", None)
os.environ["AUTO_INDEX"] = "1"

import pytest
from fastapi.testclient import TestClient

from task4_search_api.app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:          # runs the lifespan (model load + indexing)
        yield c


@pytest.fixture
def headers():
    return {"X-API-Key": "test-key"}
