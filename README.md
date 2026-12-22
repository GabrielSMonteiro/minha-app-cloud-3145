# minha-app-cloud-3145

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-1E3A5F?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Identificador](https://img.shields.io/badge/ID-aluno--3145-2E7D32?style=flat-square)](#autor)
[![Curso](https://img.shields.io/badge/EmpreendAIoT-Modulo%204.2-475569?style=flat-square)](#autor)

API REST stateless em Python com Flask desenvolvida para o Lab 1 do Módulo 4.2 de Computação em Nuvem (EmpreendAIoT, Instituto Hardware BR). O serviço expõe um endpoint de verificação de saúde identificado por `aluno-3145` e uma rota idempotente `PUT` para cadastro e atualização de itens com validação de contrato e códigos HTTP semânticos.

## Estrutura do repositório

| Arquivo | Função |
| --- | --- |
| `app.py` | Aplicação Flask com as rotas `/health` e `/itens/<item_id>` na porta `8080` |
| `requirements.txt` | Dependência mínima do projeto (`flask>=3.0.0`) |
| `.gitignore` | Evita versionar `venv/`, `__pycache__/`, arquivos `.env` e logs locais |
| `README.md` | Documentação de execução, arquitetura rápida e evidências de teste |

## Explicação rápida do código

O arquivo `app.py` sobe um servidor HTTP stateless em Flask escutando em `0.0.0.0:8080` e mantém um dicionário `ITENS` em memória apenas para simular persistência durante o laboratório. Cada requisição carrega todo o contexto necessário para ser atendida, sem sessão acoplada no servidor.

| Método | Rota | Payload esperado | Status | Resposta |
| --- | --- | --- | --- | --- |
| `GET` | `/health` | Nenhum | `200 OK` | `{"aluno_id": "aluno-3145", "status": "ok"}` |
| `PUT` | `/itens/<item_id>` | `{"nome": "Sensor-3145"}` | `200 OK` | `{"id": "1", "nome": "Sensor-3145"}` |
| `PUT` | `/itens/<item_id>` | JSON sem o campo `nome` | `400 Bad Request` | `{"erro": "campo 'nome' obrigatorio"}` |

Na rota `PUT /itens/<item_id>`, o servidor lê o corpo JSON com `request.get_json(silent=True) or {}` para evitar exceções caso o corpo venha vazio ou malformado. Se a chave `nome` não existir no JSON recebido, a API interrompe o fluxo e devolve HTTP `400` explicando o campo ausente; quando válida, grava o item sob a chave `item_id` de forma idempotente e retorna `200` com o recurso salvo.

## Como executar

No Google Cloud Shell ou em ambiente local com Python 3:

```bash
git clone https://github.com/GabrielSMonteiro/minha-app-cloud-3145.git minha-app-cloud
cd minha-app-cloud
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Em outro terminal, execute os testes de contrato com `curl -v`.

## Saídas registradas na validação com `curl -v`

### 1. Health check com `GET /health`

```text
$ curl -v http://localhost:8080/health
* Host localhost:8080 was resolved.
* IPv6: ::1
* IPv4: 127.0.0.1
*   Trying [::1]:8080...
* connect to ::1 port 8080 from :: port 57504 failed: Connection refused
*   Trying 127.0.0.1:8080...
* Established connection to localhost (127.0.0.1 port 8080) from 127.0.0.1 port 57505
* using HTTP/1.x
> GET /health HTTP/1.1
> Host: localhost:8080
> User-Agent: curl/8.23.0
> Accept: */*
>
* Request completely sent off
< HTTP/1.1 200 OK
< Server: Werkzeug/3.1.9 Python/3.11.9
< Date: Tue, 22 Dec 2026 19:26:53 GMT
< Content-Type: application/json
< Content-Length: 40
< Connection: close
<
{"aluno_id":"aluno-3145","status":"ok"}
```

### 2. Cadastro válido com `PUT /itens/1`

```text
$ curl -v -X PUT http://localhost:8080/itens/1 -H "Content-Type: application/json" -d '{"nome":"Sensor-3145"}'
* Host localhost:8080 was resolved.
* IPv6: ::1
* IPv4: 127.0.0.1
*   Trying [::1]:8080...
* connect to ::1 port 8080 from :: port 57506 failed: Connection refused
*   Trying 127.0.0.1:8080...
* Established connection to localhost (127.0.0.1 port 8080) from 127.0.0.1 port 57507
* using HTTP/1.x
> PUT /itens/1 HTTP/1.1
> Host: localhost:8080
> User-Agent: curl/8.23.0
> Accept: */*
> Content-Type: application/json
> Content-Length: 22
>
* upload completely sent off: 22 bytes
< HTTP/1.1 200 OK
< Server: Werkzeug/3.1.9 Python/3.11.9
< Date: Tue, 22 Dec 2026 19:26:53 GMT
< Content-Type: application/json
< Content-Length: 32
< Connection: close
<
{"id":"1","nome":"Sensor-3145"}
```

### 3. Chamada inválida sem o campo `nome` comprovando HTTP `400`

```text
$ curl -v -X PUT http://localhost:8080/itens/1 -H "Content-Type: application/json" -d '{}'
* Host localhost:8080 was resolved.
* IPv6: ::1
* IPv4: 127.0.0.1
*   Trying [::1]:8080...
* connect to ::1 port 8080 from :: port 57508 failed: Connection refused
*   Trying 127.0.0.1:8080...
* Established connection to localhost (127.0.0.1 port 8080) from 127.0.0.1 port 57509
* using HTTP/1.x
> PUT /itens/1 HTTP/1.1
> Host: localhost:8080
> User-Agent: curl/8.23.0
> Accept: */*
> Content-Type: application/json
> Content-Length: 2
>
* upload completely sent off: 2 bytes
< HTTP/1.1 400 BAD REQUEST
< Server: Werkzeug/3.1.9 Python/3.11.9
< Date: Tue, 22 Dec 2026 19:26:53 GMT
< Content-Type: application/json
< Content-Length: 36
< Connection: close
<
{"erro":"campo 'nome' obrigatorio"}
```

## Por que retornar HTTP 400 em vez de 200

Retornar HTTP 400 em vez de 200 permite que gateways, logs e ferramentas de monitoramento diferenciem requisições inválidas de chamadas bem sucedidas apenas pelo código de status, sem inspecionar o corpo JSON de cada resposta. Assim, erros de contrato do cliente ficam isolados nas métricas 4xx, evitando falhas mascaradas ou alertas falsos de indisponibilidade do servidor e acelerando o diagnóstico em sistemas distribuídos.

## Autor

<table>
  <tr>
    <td align="center" width="110">
      <a href="https://github.com/GabrielSMonteiro">
        <img src="https://avatars.githubusercontent.com/u/100171830?v=4&s=160" width="90" alt="Gabriel Santos Monteiro" />
      </a>
    </td>
    <td>
      <strong>Gabriel Santos Monteiro</strong><br />
      Identificador no curso: <code>aluno-3145</code><br />
      EmpreendAIoT, Capacitação Básica, Módulo 4.2 de Computação em Nuvem<br />
      GitHub: <a href="https://github.com/GabrielSMonteiro">@GabrielSMonteiro</a>
    </td>
  </tr>
</table>
