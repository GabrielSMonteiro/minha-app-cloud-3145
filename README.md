# minha-app-cloud-3145

API REST stateless em Python com Flask desenvolvida para o Lab 1 do Modulo 4.2 de Computacao em Nuvem.

## Execucao

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

## Validacao com curl

```bash
curl -v http://localhost:8080/health
curl -v -X PUT http://localhost:8080/itens/1 -H "Content-Type: application/json" -d '{"nome":"Sensor-3145"}'
curl -v -X PUT http://localhost:8080/itens/1 -H "Content-Type: application/json" -d '{}'
```
