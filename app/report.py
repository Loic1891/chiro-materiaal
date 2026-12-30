"""Rapporten in CSV."""

import csv
from datetime import date

from app.config import get_export_map
from app.database import get_alle_materiaal, get_beschikbaar, get_niet_terug


def _schrijf_csv(bestandsnaam, kopregel, rijen):
    """Schrijft een CSV-bestand in de exportmap en geeft het pad terug."""
    pad = get_export_map() / bestandsnaam
    with open(pad, "w", newline="", encoding="utf-8-sig") as bestand:
        writer = csv.writer(bestand, delimiter=";")
        writer.writerow(kopregel)
        writer.writerows(rijen)
    return pad


def rapport_niet_terug(groep=None):
    """Rapport van materiaal dat nog niet terug is, eventueel voor één groep."""
    rijen = [
        (g.groep, naam, g.aantal, g.datum_uit, g.opmerking or "")
        for g, naam in get_niet_terug(groep)
    ]
    rijen.sort()

    deel = ""
    if groep:
        deel = "_" + groep.lower().replace("'", "")
    bestandsnaam = f"niet_terug{deel}_{date.today()}.csv"
    kopregel = ["Groep", "Materiaal", "Aantal", "Meegenomen op", "Opmerking"]
    return _schrijf_csv(bestandsnaam, kopregel, rijen)


def rapport_voorraad():
    """Rapport van alle materiaal met totaal, buiten en beschikbaar."""
    rijen = []
    for m in get_alle_materiaal():
        beschikbaar = get_beschikbaar(m.id)
        rijen.append((m.naam, m.categorie, m.aantal_totaal,
                      m.aantal_totaal - beschikbaar, beschikbaar))

    bestandsnaam = f"voorraad_{date.today()}.csv"
    kopregel = ["Materiaal", "Categorie", "Totaal", "Buiten", "Beschikbaar"]
    return _schrijf_csv(bestandsnaam, kopregel, rijen)