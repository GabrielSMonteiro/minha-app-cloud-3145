import json
import os
from datetime import datetime, timezone

DEVICE_ID = "sensor-3145"
FILA_PATH = os.path.join("dados", "fila_iot_3145.jsonl")
DLQ_PATH = os.path.join("dados", "dlq_iot_3145.jsonl")
PROCESSADOS_PATH = os.path.join("dados", "processados_iot_3145.jsonl")
RESUMO_PATH = os.path.join("dados", "resumo_iot_3145.json")

CAMPOS_OBRIGATORIOS = ("event_id", "device_id", "timestamp", "temperatura_c", "umidade_pct")


def validar_evento(evento):
    if not isinstance(evento, dict):
        return False, "payload nao e um objeto JSON"

    faltantes = [c for c in CAMPOS_OBRIGATORIOS if c not in evento]
    if faltantes:
        return False, f"campos obrigatorios ausentes: {', '.join(faltantes)}"

    temp = evento["temperatura_c"]
    umid = evento["umidade_pct"]
    if not isinstance(temp, (int, float)) or not (-40.0 <= temp <= 120.0):
        return False, f"temperatura_c invalida ({temp})"
    if not isinstance(umid, (int, float)) or not (0.0 <= umid <= 100.0):
        return False, f"umidade_pct invalida ({umid})"

    return True, None


def salvar_linha(caminho, dado):
    with open(caminho, "a", encoding="utf-8") as f:
        f.write(json.dumps(dado, ensure_ascii=False) + "\n")


def main():
    for path in (DLQ_PATH, PROCESSADOS_PATH):
        if os.path.exists(path):
            os.remove(path)

    vistos = set()
    recebidos = 0
    processados = 0
    duplicados = 0
    invalidos = 0
    soma_temp = 0.0
    soma_umid = 0.0
    ids_processados = []
    eventos_dlq = []

    with open(FILA_PATH, "r", encoding="utf-8") as fila:
        for linha in fila:
            linha = linha.strip()
            if not linha:
                continue

            recebidos += 1
            agora = datetime.now(timezone.utc).isoformat()

            try:
                evento = json.loads(linha)
            except json.JSONDecodeError as exc:
                invalidos += 1
                item_dlq = {"motivo": f"JSON invalido: {exc}", "payload_bruto": linha, "isolado_em": agora}
                eventos_dlq.append(item_dlq)
                salvar_linha(DLQ_PATH, item_dlq)
                print(f"[{agora}] [DLQ] payload corrompido isolado ({item_dlq['motivo']})")
                continue

            valido, motivo = validar_evento(evento)
            if not valido:
                invalidos += 1
                item_dlq = {
                    "event_id": evento.get("event_id"),
                    "device_id": evento.get("device_id"),
                    "motivo": motivo,
                    "evento": evento,
                    "isolado_em": agora,
                }
                eventos_dlq.append(item_dlq)
                salvar_linha(DLQ_PATH, item_dlq)
                print(
                    f"[{agora}] [DLQ] event_id={evento.get('event_id')} "
                    f"device_id={evento.get('device_id')} isolado na DLQ "
                    f"(motivo: {motivo}; contagem mantida em {processados})"
                )
                continue

            event_id = evento["event_id"]
            if event_id in vistos:
                duplicados += 1
                print(
                    f"[{agora}] [DUPLICADO] event_id={event_id} "
                    f"device_id={evento['device_id']} ignorado por idempotencia "
                    f"(contagem mantida em {processados})"
                )
                continue

            vistos.add(event_id)
            processados += 1
            soma_temp += evento["temperatura_c"]
            soma_umid += evento["umidade_pct"]
            ids_processados.append(event_id)
            salvar_linha(PROCESSADOS_PATH, evento)

            print(
                f"[{agora}] [PROCESSADO] event_id={event_id} "
                f"device_id={evento['device_id']} temp={evento['temperatura_c']}C "
                f"umidade={evento['umidade_pct']}% (contagem={processados})"
            )

    resumo = {
        "aluno_id": "aluno-3145",
        "device_id": DEVICE_ID,
        "total_recebidos": recebidos,
        "total_processados": processados,
        "total_duplicados_ignorados": duplicados,
        "total_invalidos_dlq": invalidos,
        "temperatura_media_c": round(soma_temp / processados, 2) if processados else None,
        "umidade_media_pct": round(soma_umid / processados, 2) if processados else None,
        "event_ids_processados": ids_processados,
        "dlq_resumo": [{"event_id": i.get("event_id"), "motivo": i["motivo"]} for i in eventos_dlq],
        "atualizado_em": datetime.now(timezone.utc).isoformat(),
    }

    with open(RESUMO_PATH, "w", encoding="utf-8") as f:
        json.dump(resumo, f, indent=2, ensure_ascii=False)

    print(
        f"Processamento concluido ({DEVICE_ID}): recebidos={recebidos}, "
        f"processados={processados}, duplicados_ignorados={duplicados}, "
        f"invalidos_dlq={invalidos}."
    )
    print(f"Resumo salvo em {RESUMO_PATH}")


if __name__ == "__main__":
    main()
