from app import app


def test_health_endpoint():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "ok"
    assert body["aluno_id"] == "aluno-0000"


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
