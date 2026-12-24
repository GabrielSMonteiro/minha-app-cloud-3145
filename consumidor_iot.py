import json
import os
from datetime import datetime, timezone

DEVICE_ID = "sensor-3145"
FILA_PATH = os.path.join("dados", "fila_iot_3145.jsonl")
DLQ_PATH = os.path.join("dados", "dlq_iot_3145.jsonl")
PROCESSADOS_PATH = os.path.join("dados", "processados_iot_3145.jsonl")
RESUMO_PATH = os.path.join("dados", "resumo_iot_3145.json")


def validar_evento(evento):
    if not isinstance(evento, dict):
        return False, "payload nao e um objeto JSON"

    campos_obrigatorios = (
        "event_id",
        "device_id",
        "timestamp",
        "temperatura_c",
        "umidade_pct",
    )
    faltantes = [c for c in campos_obrigatorios if c not in evento]
    if faltantes:
        return False, f"campos obrigatorios ausentes: {', '.join(faltantes)}"

    temp = evento["temperatura_c"]
    umid = evento["umidade_pct"]
    if not isinstance(temp, (int, float)) or isinstance(temp, bool):
        return False, "temperatura_c deve ser numerica"
    if not isinstance(umid, (int, float)) or isinstance(umid, bool):
        return False, "umidade_pct deve ser numerica"
    if not (-40.0 <= temp <= 120.0):
        return False, f"temperatura_c fora da faixa valida ({temp})"
    if not (0.0 <= umid <= 100.0):
        return False, f"umidade_pct fora da faixa valida ({umid})"

    return True, None


def main():
    for path in (DLQ_PATH, PROCESSADOS_PATH):
        if os.path.exists(path):
            os.remove(path)

    eventos_vistos = set()
    total_recebidos = 0
    total_processados = 0
    total_duplicados = 0
    total_invalidos = 0
    soma_temp = 0.0
    soma_umid = 0.0
    event_ids_processados = []
    eventos_dlq = []

    with open(FILA_PATH, "r", encoding="utf-8") as fila:
        for linha in fila:
            linha = linha.strip()
            if not linha:
                continue
            total_recebidos += 1
            agora = datetime.now(timezone.utc).isoformat()

            try:
                evento = json.loads(linha)
            except json.JSONDecodeError as exc:
                total_invalidos += 1
                registro_dlq = {
                    "motivo": f"JSON invalido: {exc}",
                    "payload_bruto": linha,
                    "isolado_em": agora,
                }
                eventos_dlq.append(registro_dlq)
                with open(DLQ_PATH, "a", encoding="utf-8") as dlq:
                    dlq.write(json.dumps(registro_dlq, ensure_ascii=False) + "\n")
                print(f"[{agora}] [DLQ] payload corrompido isolado ({registro_dlq['motivo']})")
                continue

            valido, motivo = validar_evento(evento)
            if not valido:
                total_invalidos += 1
                registro_dlq = {
                    "event_id": evento.get("event_id"),
                    "device_id": evento.get("device_id"),
                    "motivo": motivo,
                    "evento": evento,
                    "isolado_em": agora,
                }
                eventos_dlq.append(registro_dlq)
                with open(DLQ_PATH, "a", encoding="utf-8") as dlq:
                    dlq.write(json.dumps(registro_dlq, ensure_ascii=False) + "\n")
                print(
                    f"[{agora}] [DLQ] event_id={evento.get('event_id')} "
                    f"device_id={evento.get('device_id')} isolado na DLQ "
                    f"(motivo: {motivo}; contagem mantida em {total_processados})"
                )
                continue

            event_id = evento["event_id"]
            if event_id in eventos_vistos:
                total_duplicados += 1
                print(
                    f"[{agora}] [DUPLICADO] event_id={event_id} "
                    f"device_id={evento['device_id']} ignorado por idempotencia "
                    f"(contagem mantida em {total_processados})"
                )
                continue

            eventos_vistos.add(event_id)
            total_processados += 1
            soma_temp += evento["temperatura_c"]
            soma_umid += evento["umidade_pct"]
            event_ids_processados.append(event_id)

            with open(PROCESSADOS_PATH, "a", encoding="utf-8") as proc:
                proc.write(json.dumps(evento, ensure_ascii=False) + "\n")

            print(
                f"[{agora}] [PROCESSADO] event_id={event_id} "
                f"device_id={evento['device_id']} temp={evento['temperatura_c']}C "
                f"umidade={evento['umidade_pct']}% (contagem={total_processados})"
            )

    resumo = {
        "aluno_id": "aluno-3145",
        "device_id": DEVICE_ID,
        "total_recebidos": total_recebidos,
        "total_processados": total_processados,
        "total_duplicados_ignorados": total_duplicados,
        "total_invalidos_dlq": total_invalidos,
        "temperatura_media_c": round(soma_temp / total_processados, 2) if total_processados else None,
        "umidade_media_pct": round(soma_umid / total_processados, 2) if total_processados else None,
        "event_ids_processados": event_ids_processados,
        "dlq_resumo": [
            {"event_id": item.get("event_id"), "motivo": item["motivo"]}
            for item in eventos_dlq
        ],
        "atualizado_em": datetime.now(timezone.utc).isoformat(),
    }

    with open(RESUMO_PATH, "w", encoding="utf-8") as f:
        json.dump(resumo, f, indent=2, ensure_ascii=False)

    print(
        f"Processamento concluido ({DEVICE_ID}): recebidos={total_recebidos}, "
        f"processados={total_processados}, duplicados_ignorados={total_duplicados}, "
        f"invalidos_dlq={total_invalidos}."
    )
    print(f"Resumo salvo em {RESUMO_PATH}")


if __name__ == "__main__":
    main()
