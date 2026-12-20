import pytest

from ccm_brain import config
from ccm_brain import store


@pytest.fixture(autouse=True)
def isolated_runtime(tmp_path, monkeypatch):
    runtime = tmp_path / "runtime"
    db_path = runtime / "brain.db"
    monkeypatch.setattr(config, "RUNTIME_DIR", runtime)
    monkeypatch.setattr(config, "DB_PATH", db_path)
    monkeypatch.setattr(store, "RUNTIME_DIR", runtime)
    monkeypatch.setattr(store, "DB_PATH", db_path)
    monkeypatch.setenv("CCM_CONNECTOR", "local")
    from ccm_brain.connectors import graph_drive

    graph_drive._FILE_CACHE.clear()
    yield
    graph_drive._FILE_CACHE.clear()
