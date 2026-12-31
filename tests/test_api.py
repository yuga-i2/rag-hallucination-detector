import pytest
from fastapi.testclient import TestClient

from app import api


class FakeScorer:
    version = "fake"

    def score(self, source, answer):
        return (0.9 if answer in source else 0.1), False


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setattr(api, "load_model", lambda: (FakeScorer(), 0.5))
    with TestClient(api.app) as c:
        yield c


def test_check_and_stats(client):
    body = {"source": "The sky is blue.", "answer": "The sky is blue."}
    assert client.post("/check", json=body).json()["verdict"] == "Supported"
    body["answer"] = "The sky is green."
    assert client.post("/check", json=body).json()["verdict"] == "Not supported"
    assert len(client.get("/stats").json()["recent"]) == 2


def test_blank_input_is_rejected(client):
    assert client.post("/check", json={"source": "  ", "answer": "a"}).status_code == 422
