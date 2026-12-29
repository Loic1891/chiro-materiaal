"""Verbinding met SQLite, opzoekingen en wijzigingen."""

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


def voeg_materiaal_toe(naam, categorie, aantal_totaal, opmerking=None):
    """Voegt materiaal toe en geeft het nieuwe id terug."""
    with closing(verbind()) as conn:
        cursor = conn.execute(
            "INSERT INTO materiaal (naam, categorie, aantal_totaal, opmerking) "
            "VALUES (?, ?, ?, ?)",
            (naam, categorie, aantal_totaal, opmerking),
        )
        conn.commit()
        return cursor.lastrowid


def wijzig_materiaal(materiaal_id, naam, categorie, aantal_totaal, opmerking=None):
    """Past materiaal aan. True als er een rij gewijzigd is."""
    with closing(verbind()) as conn:
        cursor = conn.execute(
            "UPDATE materiaal SET naam = ?, categorie = ?, aantal_totaal = ?, "
            "opmerking = ? WHERE id = ?",
            (naam, categorie, aantal_totaal, opmerking, materiaal_id),
        )
        conn.commit()
        return cursor.rowcount > 0


def verwijder_materiaal(materiaal_id):
    """Verwijdert materiaal zonder geschiedenis. True als het gelukt is."""
    if get_geschiedenis(materiaal_id):
        raise ValueError("Dit materiaal heeft registraties en kan niet verwijderd worden.")
    with closing(verbind()) as conn:
        cursor = conn.execute("DELETE FROM materiaal WHERE id = ?", (materiaal_id,))
        conn.commit()
        return cursor.rowcount > 0


def registreer_uit(materiaal_id, groep, aantal, datum_uit, opmerking=None):
    """Registreert dat een groep materiaal meeneemt. Geeft het nieuwe id terug."""
    gebruik = Gebruik(None, materiaal_id, groep, aantal, datum_uit, None, opmerking)

    beschikbaar = get_beschikbaar(materiaal_id)
    if beschikbaar is None:
        raise ValueError("Onbekend materiaal.")
    if gebruik.aantal > beschikbaar:
        raise ValueError(f"Slechts {beschikbaar} stuk(s) beschikbaar.")

    with closing(verbind()) as conn:
        cursor = conn.execute(
            "INSERT INTO gebruik (materiaal_id, groep, aantal, datum_uit, opmerking) "
            "VALUES (?, ?, ?, ?, ?)",
            (gebruik.materiaal_id, gebruik.groep, gebruik.aantal,
             gebruik.datum_uit, gebruik.opmerking),
        )
        conn.commit()
        return cursor.lastrowid


def registreer_terug(gebruik_id, datum_terug, opmerking=None):
    """Zet een registratie op 'terug'. False als ze al terug of onbekend was."""
    with closing(verbind()) as conn:
        cursor = conn.execute(
            "UPDATE gebruik SET datum_terug = ?, opmerking = COALESCE(?, opmerking) "
            "WHERE id = ? AND datum_terug IS NULL",
            (datum_terug, opmerking, gebruik_id),
        )
        conn.commit()
        return cursor.rowcount > 0