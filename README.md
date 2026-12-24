# minha-app-cloud-3145

API simples em Python com Flask usada nos laboratórios de Computação em Nuvem (`aluno-3145`).

## Endpoints

- `GET /health`: retorna `{"status": "ok", "aluno_id": "aluno-3145"}` (HTTP 200).
- `PUT /itens/<item_id>`: recebe `{"nome": "..."}` e retorna o item salvo (HTTP 200), ou erro (HTTP 400) se o campo `nome` não for enviado.

## Como rodar

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

A aplicação sobe na porta `8080`.

## Testes manuais com curl

```bash
curl -v http://localhost:8080/health
curl -v -X PUT http://localhost:8080/itens/1 -H "Content-Type: application/json" -d '{"nome":"Sensor-3145"}'
curl -v -X PUT http://localhost:8080/itens/1 -H "Content-Type: application/json" -d '{}'
```

## Testes automatizados e CI

Os testes ficam em `test_app.py` e rodam automaticamente no GitHub Actions (`.github/workflows/ci.yml`) a cada `push` ou `pull_request`.

Para rodar localmente:

```bash
pip install pytest
pytest -v
```
