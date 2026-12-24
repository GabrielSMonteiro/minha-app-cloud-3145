from app import app
from consumidor_iot import validar_evento


def test_health_endpoint():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "ok"
    assert body["aluno_id"] == "aluno-3145"


def test_put_item_valido():
    client = app.test_client()
    resp = client.put("/itens/1", json={"nome": "Sensor-3145"})
    assert resp.status_code == 200
    assert resp.get_json() == {"id": "1", "nome": "Sensor-3145"}


def test_put_item_sem_nome_retorna_400():
    client = app.test_client()
    resp = client.put("/itens/1", json={})
    assert resp.status_code == 400
    assert resp.get_json() == {"erro": "campo 'nome' obrigatorio"}


def test_resumo_iot_endpoint():
    client = app.test_client()
    resp = client.get("/resumo")
    assert resp.status_code == 200
    assert resp.headers.get("X-Aluno-Id") == "aluno-3145"
    body = resp.get_json()
    assert body["aluno_id"] == "aluno-3145"
    assert body["device_id"] == "sensor-3145"
    assert body["total_processados"] == 5
    assert body["total_duplicados_ignorados"] == 1
    assert body["total_invalidos_dlq"] == 1


def test_validar_evento_rejeita_invalido():
    valido, motivo = validar_evento(
        {
            "event_id": "evt-1",
            "device_id": "sensor-3145",
            "timestamp": "2026-12-24T00:00:00+00:00",
            "temperatura_c": "erro_leitura",
        }
    )
    assert valido is False
    assert motivo is not None
