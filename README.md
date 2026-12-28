# minha-app-cloud-3145

Projeto da disciplina de Computação em Nuvem (`aluno-3145`). Reúne um simulador de sensor IoT, mensageria com RabbitMQ, consumidor com controle de duplicados e DLQ, script em lote para gerar o resumo e uma API REST em Flask publicada na Vercel.

Endpoint publicado: https://minha-app-cloud-3145.vercel.app/resumo

## Estrutura do repositório

- `app.py`: API REST em Flask (`/health`, `PUT /itens/<item_id>` e `/resumo`).
- `iot/fila.py`: conexão com o RabbitMQ e criação das filas e exchanges (`iot-3145`, `eventos-3145`, `iot-3145-dlx` e `dlq-3145`).
- `iot/simulador.py`: envia 5 eventos válidos de `sensor-3145`, 1 duplicado e 1 inválido.
- `iot/consumidor.py`: valida as mensagens recebidas, grava no SQLite antes do ACK manual e envia eventos inválidos para a DLQ.
- `iot/armazenamento.py`: gravação em SQLite com `event_id` como chave primária.
- `iot/gerar_resumo.py`: script em lote que gera `dados/resumo_iot_3145.json`.
- `tests/`: 23 testes automatizados em `pytest`.
- `Dockerfile` e `docker-compose.yml`: imagem sem permissão de root (`appuser`) e execução conjunta dos serviços.
- `.github/workflows/ci.yml`: execução dos testes em PRs e publicação da imagem no GHCR ao atualizar a `main`.

## Endpoints da API

- `GET /health`: retorna HTTP `200` com `{"status": "ok", "aluno_id": "aluno-3145"}`.
- `PUT /itens/<item_id>`: retorna HTTP `200` com o item validado, ou HTTP `400` quando `nome` está ausente ou vazio.
- `GET /resumo`: retorna HTTP `200` com o resumo salvo em `dados/resumo_iot_3145.json`, ou HTTP `404` se o arquivo não existir.

A API é stateless (não guarda estado em memória entre requisições) e adiciona o cabeçalho `X-Aluno-Id: aluno-3145` em todas as respostas.

## Execução com Docker Compose

```bash
docker compose up -d --build
docker compose logs -f consumidor
docker compose --profile batch run --rm resumo
curl http://localhost:8080/resumo
```

O comando `up` sobe o RabbitMQ, a API, o consumidor e o simulador. O simulador envia as 7 mensagens e encerra com código `0`, enquanto o consumidor continua rodando. O serviço `resumo` (perfil `batch`) gera o arquivo JSON lido pela API.

Para parar e remover os contêineres e volumes:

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
