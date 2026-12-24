import json
import os
from flask import Flask, jsonify, make_response, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESUMO_IOT_PATH = os.path.join(BASE_DIR, "dados", "resumo_iot_3145.json")

ITENS = {}


@app.route("/", methods=["GET"])
def index():
    return jsonify(
        {
            "servico": "minha-app-cloud-3145",
            "aluno_id": "aluno-3145",
            "endpoints": ["/health", "/itens/<item_id>", "/resumo"],
        }
    ), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "aluno_id": "aluno-3145"}), 200


@app.route("/itens/<item_id>", methods=["PUT"])
def upsert_item(item_id):
    dados = request.get_json(silent=True) or {}
    if "nome" not in dados:
        return jsonify({"erro": "campo 'nome' obrigatorio"}), 400
    ITENS[item_id] = {"id": item_id, "nome": dados["nome"]}
    return jsonify(ITENS[item_id]), 200


@app.route("/resumo", methods=["GET"])
def resumo_iot():
    if not os.path.exists(RESUMO_IOT_PATH):
        return jsonify({"erro": "resumo IoT ainda nao processado"}), 404
    with open(RESUMO_IOT_PATH, "r", encoding="utf-8") as f:
        resumo = json.load(f)
    resp = make_response(jsonify(resumo), 200)
    resp.headers["X-Aluno-Id"] = "aluno-3145"
    return resp


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
