import json

import pytest

from app import app


@pytest.fixture
def client():
    return app.test_client()


def test_health_retorna_200_com_identificador(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok", "aluno_id": "aluno-3145"}
    assert resp.headers["X-Aluno-Id"] == "aluno-0000"


def test_put_item_valido(client):
    resp = client.put("/itens/1", json={"nome": "Sensor-3145"})
    assert resp.status_code == 200
    assert resp.get_json() == {"id": "1", "nome": "Sensor-3145"}


def test_put_e_idempotente(client):
    primeira = client.put("/itens/7", json={"nome": "Sensor-3145"})
    segunda = client.put("/itens/7", json={"nome": "Sensor-3145"})
    assert primeira.get_json() == segunda.get_json()


@pytest.mark.parametrize(
    "corpo",
    [{}, {"nome": ""}, {"nome": "   "}, {"nome": 123}, ["Sensor-3145"]],
)
def test_put_invalido_retorna_400(client, corpo):
    resp = client.put("/itens/1", json=corpo)
    assert resp.status_code == 400
    assert "erro" in resp.get_json()


def test_put_sem_json_retorna_400(client):
    resp = client.put("/itens/1", data="nome=Sensor", content_type="text/plain")
    assert resp.status_code == 400


def test_verbo_nao_permitido_retorna_405(client):
    assert client.post("/health").status_code == 405
    assert client.delete("/itens/1").status_code == 405


def test_resumo_retorna_arquivo_processado(client, tmp_path, monkeypatch):
    arquivo = tmp_path / "resumo.json"
    arquivo.write_text(json.dumps({"device_id": "sensor-3145", "total_processados": 5}), encoding="utf-8")
    monkeypatch.setitem(app.config, "RESUMO_PATH", str(arquivo))
    resp = client.get("/resumo")
    assert resp.status_code == 200
    assert resp.get_json()["total_processados"] == 5


def test_resumo_inexistente_retorna_404(client, tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "RESUMO_PATH", str(tmp_path / "nao_existe.json"))
    assert client.get("/resumo").status_code == 404
