# minha-app-cloud-3145

Projeto da disciplina de Computação em Nuvem (`aluno-3145`). Começou como uma API Flask simples nos primeiros labs e virou uma solução de ponta a ponta: um simulador IoT publica leituras no RabbitMQ, um consumidor idempotente grava no banco e manda o que é inválido para uma DLQ, e a API publicada na Vercel expõe o resumo processado.

Endpoint publicado: https://minha-app-cloud-3145.vercel.app/resumo

## Estrutura

| Caminho | O que tem |
| --- | --- |
| `app.py` | API REST (`/health`, `PUT /itens/<id>`, `/resumo`) |
| `iot/simulador.py` | Publica 5 leituras válidas, 1 duplicada e 1 inválida |
| `iot/consumidor.py` | Valida, grava no SQLite e só então dá ACK; inválido vai para a DLQ |
| `iot/gerar_resumo.py` | Job em lote que monta `dados/resumo_iot_3145.json` |
| `iot/fila.py` | Conexão e topologia do RabbitMQ (exchange, fila, DLX e DLQ) |
| `tests/` | Testes da API e do pipeline, rodados no GitHub Actions |
| `Dockerfile`, `docker-compose.yml` | Imagem não-root e stack completa |
| `docs/` | Relatório do projeto |

## API

| Método | Rota | Resposta |
| --- | --- | --- |
| `GET` | `/health` | `200` com `{"status": "ok", "aluno_id": "aluno-3145"}` |
| `PUT` | `/itens/<id>` | `200` com o item, ou `400` se `nome` faltar ou vier vazio |
| `GET` | `/resumo` | `200` com o resumo do pipeline, ou `404` se ainda não foi gerado |

A API não guarda estado em memória: o `PUT` valida e devolve o recurso, e o `/resumo` lê um arquivo gerado pelo pipeline. Toda resposta leva o header `X-Aluno-Id`.

## Rodando o pipeline

Precisa só do Docker.

```bash
docker compose up -d --build
docker compose logs -f consumidor
docker compose --profile batch run --rm resumo
curl http://localhost:8080/resumo
```

O `up` sobe o RabbitMQ, a API, o consumidor e o simulador. O simulador publica as 7 mensagens e encerra; o consumidor fica escutando. Depois o serviço `resumo` (perfil `batch`) gera o JSON que a API serve.

Para começar do zero: `docker compose down -v`.

## Testes

```bash
pip install -r requirements.txt pytest
pytest -v
```

## Fluxo de trabalho

A `main` é protegida: mudança entra por Pull Request e só pode ser mesclada com o job `validar-api` verde. Quando a `main` recebe um push, o Actions publica a imagem em `ghcr.io/gabrielsmonteiro/minha-app-cloud:3145-v2` e a Vercel faz o deploy da API.
