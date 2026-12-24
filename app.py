import json
import os

from flask import Flask, jsonify, request

ALUNO_ID = "aluno-3145"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.config["RESUMO_PATH"] = os.getenv(
    "RESUMO_PATH", os.path.join(BASE_DIR, "dados", "resumo_iot_3145.json")
)


@app.after_request
def identificar_resposta(resp):
    resp.headers["X-Aluno-Id"] = ALUNO_ID
    return resp


@app.get("/")
def index():
    return jsonify(
        {
            "servico": "minha-app-cloud-3145",
            "aluno_id": ALUNO_ID,
            "endpoints": ["/health", "/itens/<item_id>", "/resumo"],
        }
    )


@app.get("/health")
def health():
    return jsonify({"status": "ok", "aluno_id": ALUNO_ID})


@app.put("/itens/<item_id>")
def upsert_item(item_id):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or "nome" not in dados:
        return jsonify({"erro": "campo 'nome' obrigatorio"}), 400
    nome = dados["nome"]
    if not isinstance(nome, str) or not nome.strip():
        return jsonify({"erro": "campo 'nome' deve ser um texto nao vazio"}), 400
    return jsonify({"id": item_id, "nome": nome.strip()})


@app.get("/resumo")
def resumo():
    caminho = app.config["RESUMO_PATH"]
    if not os.path.exists(caminho):
        return jsonify({"erro": "resumo ainda nao processado"}), 404
    with open(caminho, encoding="utf-8") as f:
        return jsonify(json.load(f))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
