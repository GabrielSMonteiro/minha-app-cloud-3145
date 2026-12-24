import json
import os

from iot.armazenamento import abrir_banco, agora
from iot.fila import DEVICE_ID, DLQ, conectar


def contar_dlq():
    try:
        conexao = conectar(tentativas=3)
    except RuntimeError:
        return None
    canal = conexao.channel()
    total = canal.queue_declare(queue=DLQ, durable=True, passive=True).method.message_count
    conexao.close()
    return total


def montar_resumo(con, mensagens_dlq=None):
    linhas = con.execute(
        "SELECT event_id, temperatura_c, umidade_pct FROM eventos_processados ORDER BY rowid"
    ).fetchall()
    situacoes = dict(con.execute("SELECT situacao, COUNT(*) FROM recebimentos GROUP BY situacao").fetchall())
    invalidos = con.execute(
        "SELECT event_id, motivo FROM recebimentos WHERE situacao = 'invalido' ORDER BY id"
    ).fetchall()

    processados = len(linhas)
    return {
        "aluno_id": "aluno-3145",
        "device_id": DEVICE_ID,
        "total_recebidos": sum(situacoes.values()),
        "total_processados": processados,
        "total_duplicados_ignorados": situacoes.get("duplicado", 0),
        "total_invalidos_dlq": situacoes.get("invalido", 0),
        "mensagens_na_dlq": mensagens_dlq,
        "temperatura_media_c": round(sum(l[1] for l in linhas) / processados, 2) if processados else None,
        "umidade_media_pct": round(sum(l[2] for l in linhas) / processados, 2) if processados else None,
        "event_ids_processados": [l[0] for l in linhas],
        "dlq_resumo": [{"event_id": e, "motivo": m} for e, m in invalidos],
        "atualizado_em": agora(),
    }


def main():
    con = abrir_banco(os.getenv("DB_PATH", os.path.join("estado", "eventos_3145.db")))
    destino = os.getenv("RESUMO_PATH", os.path.join("dados", "resumo_iot_3145.json"))
    resumo = montar_resumo(con, contar_dlq())

    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(resumo, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(json.dumps(resumo, indent=2, ensure_ascii=False), flush=True)
    print(f"Resumo salvo em {destino}", flush=True)


if __name__ == "__main__":
    main()
