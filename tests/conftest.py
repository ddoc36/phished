import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


@pytest.fixture(scope="session")
def app_module(tmp_path_factory):
    # Il database va scelto prima di importare app.py, che apre lo Store all'avvio.
    os.environ["PHISHED_DB"] = str(tmp_path_factory.mktemp("db") / "test.db")
    import app
    app.app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app_module):
    # Ogni test ha un client nuovo, quindi un cookie nuovo e un giocatore nuovo.
    return app_module.app.test_client()
