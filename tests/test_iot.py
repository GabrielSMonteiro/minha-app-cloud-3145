import json
from types import SimpleNamespace

import pytest

from iot.armazenamento import abrir_banco, contar_processados
from iot.consumidor import tratar_mensagem, validar_evento
from iot.gerar_resumo import montar_resumo


def evento(event_id="evt-1", **extra):
    base = {
        "event_id": event_id,
        "device_id": "sensor-3145",
        "timestamp": "2026-12-24T00:00:00+00:00",
        "temperatura_c": 25.0,
        "umidade_pct": 60.0,
    }
    base.update(extra)
    return base


class CanalFalso:
    def __init__(self, con):
        self.con = con
        self.chamadas = []

    def basic_ack(self, delivery_tag):
        self.chamadas.append(("ack", delivery_tag, contar_processados(self.con)))

    def basic_reject(self, delivery_tag, requeue):
        self.chamadas.append(("reject", delivery_tag, requeue))


def entregar(con, canal, tag, dado):
    corpo = dado if isinstance(dado, bytes) else json.dumps(dado).encode()
    return tratar_mensagem(con, canal, SimpleNamespace(delivery_tag=tag), corpo)


@pytest.fixture
def con():
    return abrir_banco(":memory:")


def test_validar_evento_aceita_leitura_correta():
    assert validar_evento(evento()) == (True, None)


@pytest.mark.parametrize(
    "dado",
    [
        None,
        {"event_id": "x"},
        evento(temperatura_c="erro_leitura"),
        evento(temperatura_c=500),
        evento(umidade_pct=-1),
        evento(umidade_pct=True),
    ],
)
def test_validar_evento_rejeita_invalidos(dado):
    valido, motivo = validar_evento(dado)
    assert valido is False
    assert motivo


def test_ack_so_acontece_depois_de_gravar(con):
    canal = CanalFalso(con)
    assert entregar(con, canal, 1, evento("evt-1")) == "processado"
    assert canal.chamadas == [("ack", 1, 1)]


def test_duplicado_nao_altera_contagem(con):
    canal = CanalFalso(con)
    entregar(con, canal, 1, evento("evt-1"))
    assert entregar(con, canal, 2, evento("evt-1")) == "duplicado"
    assert contar_processados(con) == 1
    assert canal.chamadas[-1] == ("ack", 2, 1)


def test_invalido_vai_para_dlq_sem_requeue(con):
    canal = CanalFalso(con)
    assert entregar(con, canal, 1, evento("evt-9", temperatura_c="erro_leitura")) == "invalido"
    assert entregar(con, canal, 2, b"{nao e json") == "invalido"
    assert canal.chamadas == [("reject", 1, False), ("reject", 2, False)]
    assert contar_processados(con) == 0


def test_resumo_reflete_pipeline(con):
    canal = CanalFalso(con)
    for i in range(1, 6):
        entregar(con, canal, i, evento(f"evt-{i}", temperatura_c=20.0 + i, umidade_pct=50.0))
    entregar(con, canal, 6, evento("evt-2", temperatura_c=22.0, umidade_pct=50.0))
    entregar(con, canal, 7, evento("evt-x", temperatura_c="erro_leitura"))

    resumo = montar_resumo(con, mensagens_dlq=1)
    assert resumo["total_recebidos"] == 7
    assert resumo["total_processados"] == 5
    assert resumo["total_duplicados_ignorados"] == 1
    assert resumo["total_invalidos_dlq"] == 1
    assert resumo["temperatura_media_c"] == 23.0
    assert resumo["dlq_resumo"][0]["event_id"] == "evt-x"
