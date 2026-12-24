import json
import os

from iot.armazenamento import (
    abrir_banco,
    agora,
    contar_processados,
    registrar_invalido,
    registrar_valido,
)
from iot.fila import DLQ, FILA, conectar, declarar_topologia

CAMPOS_OBRIGATORIOS = ("event_id", "device_id", "timestamp", "temperatura_c", "umidade_pct")


def validar_evento(evento):
    if not isinstance(evento, dict):
        return False, "payload nao e um objeto JSON"

    faltantes = [c for c in CAMPOS_OBRIGATORIOS if c not in evento]
    if faltantes:
        return False, f"campos obrigatorios ausentes: {', '.join(faltantes)}"

    temp = evento["temperatura_c"]
    umid = evento["umidade_pct"]
    if isinstance(temp, bool) or not isinstance(temp, (int, float)) or not -40 <= temp <= 120:
        return False, f"temperatura_c invalida ({temp})"
    if isinstance(umid, bool) or not isinstance(umid, (int, float)) or not 0 <= umid <= 100:
        return False, f"umidade_pct invalida ({umid})"

    return True, None


def tratar_mensagem(con, canal, metodo, corpo):
    tag = metodo.delivery_tag
    try:
        evento = json.loads(corpo)
    except (json.JSONDecodeError, UnicodeDecodeError):
        evento = None

    event_id = evento.get("event_id") if isinstance(evento, dict) else None
    device_id = evento.get("device_id") if isinstance(evento, dict) else None
    valido, motivo = validar_evento(evento)

    if not valido:
        registrar_invalido(con, event_id, motivo)
        canal.basic_reject(delivery_tag=tag, requeue=False)
        print(
            f"[{agora()}] [DLQ] event_id={event_id} device_id={device_id} rejeitado sem requeue "
            f"e roteado para {DLQ} (motivo: {motivo}; contagem mantida em {contar_processados(con)})",
            flush=True,
        )
        return "invalido"

    if registrar_valido(con, evento):
        total = contar_processados(con)
        canal.basic_ack(delivery_tag=tag)
        print(
            f"[{agora()}] [PROCESSADO] event_id={event_id} device_id={device_id} "
            f"temp={evento['temperatura_c']}C umidade={evento['umidade_pct']}% gravado no banco "
            f"(contagem={total}); ACK delivery_tag={tag}",
            flush=True,
        )
        return "processado"

    total = contar_processados(con)
    canal.basic_ack(delivery_tag=tag)
    print(
        f"[{agora()}] [DUPLICADO] event_id={event_id} device_id={device_id} ja estava no banco, "
        f"ignorado por idempotencia (contagem mantida em {total}); ACK delivery_tag={tag}",
        flush=True,
    )
    return "duplicado"


def main():
    con = abrir_banco(os.getenv("DB_PATH", os.path.join("estado", "eventos_3145.db")))
    conexao = conectar()
    canal = conexao.channel()
    declarar_topologia(canal)
    canal.basic_qos(prefetch_count=1)
    canal.basic_consume(
        queue=FILA,
        on_message_callback=lambda ch, metodo, props, corpo: tratar_mensagem(con, ch, metodo, corpo),
    )
    print(f"Consumidor aguardando mensagens em {FILA} (prefetch=1, ACK manual)", flush=True)
    canal.start_consuming()


if __name__ == "__main__":
    main()
