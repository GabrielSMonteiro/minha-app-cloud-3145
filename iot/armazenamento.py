import os
import sqlite3
from datetime import datetime, timezone


def agora():
    return datetime.now(timezone.utc).isoformat()


def abrir_banco(caminho):
    if caminho != ":memory:":
        os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    con = sqlite3.connect(caminho)
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS eventos_processados (
            event_id TEXT PRIMARY KEY,
            device_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            temperatura_c REAL NOT NULL,
            umidade_pct REAL NOT NULL,
            processado_em TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS recebimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT,
            situacao TEXT NOT NULL,
            motivo TEXT,
            recebido_em TEXT NOT NULL
        );
        """
    )
    return con


def registrar_valido(con, evento):
    momento = agora()
    try:
        with con:
            con.execute(
                "INSERT INTO eventos_processados VALUES (?, ?, ?, ?, ?, ?)",
                (
                    evento["event_id"],
                    evento["device_id"],
                    evento["timestamp"],
                    evento["temperatura_c"],
                    evento["umidade_pct"],
                    momento,
                ),
            )
            con.execute(
                "INSERT INTO recebimentos (event_id, situacao, recebido_em) VALUES (?, 'processado', ?)",
                (evento["event_id"], momento),
            )
        return True
    except sqlite3.IntegrityError:
        with con:
            con.execute(
                "INSERT INTO recebimentos (event_id, situacao, motivo, recebido_em) "
                "VALUES (?, 'duplicado', 'event_id ja processado', ?)",
                (evento["event_id"], momento),
            )
        return False


def registrar_invalido(con, event_id, motivo):
    with con:
        con.execute(
            "INSERT INTO recebimentos (event_id, situacao, motivo, recebido_em) VALUES (?, 'invalido', ?, ?)",
            (event_id, motivo, agora()),
        )


def contar_processados(con):
    return con.execute("SELECT COUNT(*) FROM eventos_processados").fetchone()[0]
