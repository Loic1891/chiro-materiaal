"""Verbinding met SQLite en de opzoekingen."""

import sqlite3
from contextlib import closing

from app.config import get_database_pad
from app.models import Materiaal, Gebruik


def verbind():
    """Maakt een verbinding, kolommen opvraagbaar via naam."""
    conn = sqlite3.connect(get_database_pad())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_alle_materiaal():
    """Alle materiaal als lijst van Materiaal-objecten."""
    with closing(verbind()) as conn:
        rijen = conn.execute("SELECT * FROM materiaal ORDER BY naam").fetchall()
    return [Materiaal.van_rij(rij) for rij in rijen]


def get_materiaal(materiaal_id):
    """Eén Materiaal-object, of None als het niet bestaat."""
    with closing(verbind()) as conn:
        rij = conn.execute(
            "SELECT * FROM materiaal WHERE id = ?", (materiaal_id,)
        ).fetchone()
    return Materiaal.van_rij(rij) if rij else None


def zoek_materiaal(tekst):
    """Materiaal waarvan de naam de tekst bevat."""
    with closing(verbind()) as conn:
        rijen = conn.execute(
            "SELECT * FROM materiaal WHERE naam LIKE ? ORDER BY naam",
            (f"%{tekst}%",),
        ).fetchall()
    return [Materiaal.van_rij(rij) for rij in rijen]


def get_niet_terug(groep=None):
    """Lijst van (Gebruik, materiaalnaam) die nog niet terug is.

    Met een groep enkel het materiaal van die groep.
    """
    sql = """
        SELECT g.*, m.naam AS materiaal_naam
        FROM gebruik g
        JOIN materiaal m ON m.id = g.materiaal_id
        WHERE g.datum_terug IS NULL
    """
    parameters = []
    if groep:
        sql += " AND g.groep = ?"
        parameters.append(groep)
    sql += " ORDER BY g.datum_uit"

    with closing(verbind()) as conn:
        rijen = conn.execute(sql, parameters).fetchall()
    return [(Gebruik.van_rij(rij), rij["materiaal_naam"]) for rij in rijen]


def get_geschiedenis(materiaal_id):
    """Alle registraties van één materiaal, nieuwste eerst."""
    with closing(verbind()) as conn:
        rijen = conn.execute(
            "SELECT * FROM gebruik WHERE materiaal_id = ? ORDER BY datum_uit DESC",
            (materiaal_id,),
        ).fetchall()
    return [Gebruik.van_rij(rij) for rij in rijen]


def get_beschikbaar(materiaal_id):
    """Aantal stuks dat nu in het kot ligt (totaal min wat buiten is)."""
    with closing(verbind()) as conn:
        rij = conn.execute(
            """
            SELECT m.aantal_totaal - COALESCE(SUM(g.aantal), 0) AS beschikbaar
            FROM materiaal m
            LEFT JOIN gebruik g
                   ON g.materiaal_id = m.id AND g.datum_terug IS NULL
            WHERE m.id = ?
            GROUP BY m.id
            """,
            (materiaal_id,),
        ).fetchone()
    return rij["beschikbaar"] if rij else None