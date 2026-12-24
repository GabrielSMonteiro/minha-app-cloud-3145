import json
import random
import time
import uuid
from datetime import datetime, timezone

import pika

from iot.fila import DEVICE_ID, EXCHANGE, ROUTING_KEY, conectar, declarar_topologia


def agora():
    return datetime.now(timezone.utc).isoformat()


def gerar_evento():
    return {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp": agora(),
        "temperatura_c": round(random.uniform(18.0, 42.0), 2),
        "umidade_pct": round(random.uniform(30.0, 85.0), 1),
    }


def publicar(canal, evento, rotulo):
    corpo = json.dumps(evento, ensure_ascii=False)
    canal.basic_publish(
        exchange=EXCHANGE,
        routing_key=ROUTING_KEY,
        body=corpo,
        properties=pika.BasicProperties(
            delivery_mode=pika.DeliveryMode.Persistent,
            content_type="application/json",
            message_id=evento.get("event_id"),
        ),
        mandatory=True,
    )
    print(f"[{agora()}] [INGESTAO:{rotulo}] {corpo}", flush=True)


def main():
    conexao = conectar()
    canal = conexao.channel()
    declarar_topologia(canal)
    canal.confirm_delivery()

    validos = []
    for i in range(1, 6):
        evento = gerar_evento()
        validos.append(evento)
        publicar(canal, evento, f"VALIDO-{i}")
        time.sleep(0.5)

    publicar(canal, dict(validos[1]), "DUPLICADO")
    time.sleep(0.5)

    invalido = {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp": agora(),
        "temperatura_c": "erro_leitura",
    }
    publicar(canal, invalido, "INVALIDO")

    conexao.close()
    print(
        f"Ingestao finalizada para {DEVICE_ID}: 7 mensagens publicadas com confirmacao do broker "
        "(5 validas, 1 duplicada, 1 invalida).",
        flush=True,
    )


if __name__ == "__main__":
    main()
