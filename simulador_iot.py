import json
import os
import random
import time
import uuid
from datetime import datetime, timezone

DEVICE_ID = "sensor-3145"
FILA_PATH = os.path.join("dados", "fila_iot_3145.jsonl")


def gerar_evento():
    return {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperatura_c": round(random.uniform(18.0, 42.0), 2),
        "umidade_pct": round(random.uniform(30.0, 85.0), 1),
    }


def publicar_na_fila(evento, rotulo):
    os.makedirs(os.path.dirname(FILA_PATH), exist_ok=True)
    with open(FILA_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(evento, ensure_ascii=False) + "\n")
    agora = datetime.now(timezone.utc).isoformat()
    print(f"[{agora}] [INGESTAO:{rotulo}] {json.dumps(evento, ensure_ascii=False)}")


def main():
    os.makedirs(os.path.dirname(FILA_PATH), exist_ok=True)
    if os.path.exists(FILA_PATH):
        os.remove(FILA_PATH)

    eventos_validos = []
    for i in range(1, 6):
        evento = gerar_evento()
        eventos_validos.append(evento)
        publicar_na_fila(evento, f"VALIDO-{i}")
        time.sleep(0.5)

    # Injecao proposital de 1 evento duplicado (mesmo event_id do 2o evento)
    evento_duplicado = dict(eventos_validos[1])
    publicar_na_fila(evento_duplicado, "DUPLICADO")
    time.sleep(0.5)

    # Injecao proposital de 1 evento invalido (temperatura invalida e sem umidade_pct)
    evento_invalido = {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperatura_c": "erro_leitura",
    }
    publicar_na_fila(evento_invalido, "INVALIDO")

    print(
        f"Ingestao finalizada para {DEVICE_ID}: "
        f"7 mensagens publicadas em {FILA_PATH} (5 validas, 1 duplicada, 1 invalida)."
    )


if __name__ == "__main__":
    main()
