import os
import time

import pika

DEVICE_ID = "sensor-3145"
EXCHANGE = "iot-3145"
ROUTING_KEY = "leitura"
FILA = "eventos-3145"
DLX = "iot-3145-dlx"
DLQ = "dlq-3145"


def conectar(tentativas=30):
    host = os.getenv("RABBITMQ_HOST", "localhost")
    params = pika.ConnectionParameters(host=host, heartbeat=30)
    for tentativa in range(1, tentativas + 1):
        try:
            return pika.BlockingConnection(params)
        except pika.exceptions.AMQPConnectionError:
            print(f"RabbitMQ indisponivel em {host}, tentativa {tentativa}/{tentativas}", flush=True)
            time.sleep(2)
    raise RuntimeError(f"nao foi possivel conectar ao RabbitMQ em {host}")


def declarar_topologia(canal):
    canal.exchange_declare(exchange=DLX, exchange_type="fanout", durable=True)
    canal.queue_declare(queue=DLQ, durable=True)
    canal.queue_bind(queue=DLQ, exchange=DLX)

    canal.exchange_declare(exchange=EXCHANGE, exchange_type="direct", durable=True)
    canal.queue_declare(queue=FILA, durable=True, arguments={"x-dead-letter-exchange": DLX})
    canal.queue_bind(queue=FILA, exchange=EXCHANGE, routing_key=ROUTING_KEY)
