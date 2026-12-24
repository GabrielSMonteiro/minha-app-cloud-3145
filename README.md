# minha-app-cloud-3145

Projeto da disciplina de Computação em Nuvem (`aluno-3145`). Implementa uma arquitetura de telemetria IoT e disponibilização de dados em nuvem composta por simulador de sensor, mensageria com RabbitMQ, consumidor idempotente com DLQ, consolidação em lote e API REST em Flask publicada na Vercel.

Endpoint publicado: https://minha-app-cloud-3145.vercel.app/resumo

## Estrutura do repositório

- `app.py`: API REST em Flask (`/health`, `PUT /itens/<item_id>` e `/resumo`).
- `iot/fila.py`: conexão com o RabbitMQ e declaração da topologia (`iot-3145`, `eventos-3145`, `iot-3145-dlx` e `dlq-3145`).
- `iot/simulador.py`: publica 5 eventos válidos de `sensor-3145`, 1 duplicado e 1 inválido.
- `iot/consumidor.py`: valida payloads, grava no SQLite antes de enviar o ACK manual e rejeita eventos inválidos para a DLQ.
- `iot/armazenamento.py`: persistência em SQLite com `event_id` como chave primária.
- `iot/gerar_resumo.py`: processamento em lote que gera `dados/resumo_iot_3145.json`.
- `tests/`: suíte com 23 testes automatizados em `pytest`.
- `Dockerfile` e `docker-compose.yml`: imagem não-root (`appuser`) e orquestração da pilha completa.
- `.github/workflows/ci.yml`: execução dos testes em PRs e publicação da imagem no GHCR ao atualizar a `main`.

## Endpoints da API

- `GET /health`: retorna HTTP `200` com `{"status": "ok", "aluno_id": "aluno-3145"}`.
- `PUT /itens/<item_id>`: retorna HTTP `200` com o item validado, ou HTTP `400` quando `nome` está ausente ou vazio.
- `GET /resumo`: retorna HTTP `200` com o resumo consolidado em `dados/resumo_iot_3145.json`, ou HTTP `404` se o arquivo não existir.

A API é stateless (não mantém estado em memória entre requisições) e adiciona o cabeçalho `X-Aluno-Id: aluno-3145` em todas as respostas.

## Execução com Docker Compose

```bash
docker compose up -d --build
docker compose logs -f consumidor
docker compose --profile batch run --rm resumo
curl http://localhost:8080/resumo
```

O comando `up` inicia o RabbitMQ, a API, o consumidor e o simulador. O simulador publica as 7 mensagens e encerra com código `0`, enquanto o consumidor permanece ativo. O serviço `resumo` (perfil `batch`) gera o arquivo JSON lido pela API.

Para remover os contêineres e volumes:

```bash
docker compose down -v
```

## Testes automatizados

```bash
pip install -r requirements.txt pytest
pytest -v
```

## Versionamento e CI/CD

A branch `main` é protegida e exige que o check `validar-api` passe no Pull Request antes do merge. A cada atualização na `main`, o GitHub Actions publica a imagem em `ghcr.io/gabrielsmonteiro/minha-app-cloud:3145-v2` e a Vercel atualiza o endpoint publicado.
