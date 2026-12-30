"""Terminalmenu van de applicatie."""

import sqlite3
from datetime import date, datetime

import app.database as db
import app.report as report
from app.models import GROEPEN


def vraag_tekst(vraag, verplicht=True):
    """Vraagt tekst. Bij een niet-verplicht veld geeft Enter None terug."""
    while True:
        antwoord = input(vraag).strip()
        if antwoord or not verplicht:
            return antwoord or None
        print("Dit veld is verplicht.")


def vraag_getal(vraag, minimum=0, maximum=None, standaard=None):
    """Vraagt een geheel getal binnen de grenzen. Enter geeft de standaardwaarde."""
    while True:
        antwoord = input(vraag).strip()
        if not antwoord and standaard is not None:
            return standaard
        try:
            getal = int(antwoord)
        except ValueError:
            print("Geef een geheel getal in.")
            continue
        if getal < minimum or (maximum is not None and getal > maximum):
            print("Dat getal is niet toegelaten.")
        else:
            return getal


def vraag_datum(vraag):
    """Vraagt een datum als JJJJ-MM-DD. Enter geeft vandaag."""
    while True:
        antwoord = input(f"{vraag} (Enter = vandaag): ").strip()
        if not antwoord:
            return date.today().isoformat()
        try:
            return datetime.strptime(antwoord, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Gebruik het formaat JJJJ-MM-DD, bv. 2026-12-29.")


def kies_groep():
    """Laat de gebruiker een groep kiezen uit de vaste lijst."""
    for nr, groep in enumerate(GROEPEN, start=1):
        print(f"  {nr}. {groep}")
    keuze = vraag_getal("Kies een groep: ", minimum=1, maximum=len(GROEPEN))
    return GROEPEN[keuze - 1]


def toon_materiaal(lijst):
    """Toont materiaalobjecten met het beschikbare aantal."""
    if not lijst:
        print("Niets gevonden.")
        return
    for m in lijst:
        print(f"{m} | beschikbaar: {db.get_beschikbaar(m.id)}")


def toon_alle_materiaal():
    toon_materiaal(db.get_alle_materiaal())


def zoek_op_naam():
    tekst = vraag_tekst("Zoek op naam: ")
    toon_materiaal(db.zoek_materiaal(tekst))


def toon_niet_terug(groep=None):
    resultaat = db.get_niet_terug(groep)
    if not resultaat:
        print("Alles is terug!")
        return
    for gebruik, naam in resultaat:
        print(f"{naam:<18} | {gebruik}")


def toon_niet_terug_per_groep():
    toon_niet_terug(kies_groep())


def toon_geschiedenis():
    materiaal_id = vraag_getal("Id van het materiaal: ", minimum=1)
    materiaal = db.get_materiaal(materiaal_id)
    if materiaal is None:
        print("Onbekend materiaal.")
        return
    print(materiaal)
    registraties = db.get_geschiedenis(materiaal_id)
    if not registraties:
        print("Nog nooit gebruikt.")
    for gebruik in registraties:
        print(gebruik)


def maak_rapport():
    print("1. Niet teruggebracht (alle groepen)")
    print("2. Niet teruggebracht (één groep)")
    print("3. Voorraad")
    keuze = vraag_getal("Kies een rapport: ", minimum=1, maximum=3)
    if keuze == 1:
        pad = report.rapport_niet_terug()
    elif keuze == 2:
        pad = report.rapport_niet_terug(kies_groep())
    else:
        pad = report.rapport_voorraad()
    print(f"Rapport opgeslagen: {pad}")


def kies_materiaal():
    """Vraagt een id en geeft het Materiaal-object, of None als het niet bestaat."""
    materiaal = db.get_materiaal(
        vraag_getal("Id van het materiaal: ", minimum=1)
    )
    if materiaal is None:
        print("Onbekend materiaal.")
    return materiaal


def nieuw_materiaal():
    naam = vraag_tekst("Naam: ")
    categorie = vraag_tekst("Categorie (bv. spel, sport, knutsel, kamp): ")
    aantal = vraag_getal("Aantal stuks: ", minimum=0)
    opmerking = vraag_tekst("Opmerking (optioneel): ", verplicht=False)
    nieuw_id = db.voeg_materiaal_toe(naam, categorie, aantal, opmerking)
    print(f"Materiaal toegevoegd met id {nieuw_id}.")


def pas_materiaal_aan():
    materiaal = kies_materiaal()
    if materiaal is None:
        return
    print(materiaal)
    print("Enter laat de huidige waarde staan.")
    naam = input(f"Naam [{materiaal.naam}]: ").strip() or materiaal.naam
    categorie = (
        input(f"Categorie [{materiaal.categorie}]: ").strip()
        or materiaal.categorie
    )
    buiten = materiaal.aantal_totaal - db.get_beschikbaar(materiaal.id)
    aantal = vraag_getal(
        f"Aantal stuks [{materiaal.aantal_totaal}]: ",
        minimum=buiten,
        standaard=materiaal.aantal_totaal,
    )
    opmerking = (
        input(f"Opmerking [{materiaal.opmerking or ''}]: ").strip()
        or materiaal.opmerking
    )
    db.wijzig_materiaal(materiaal.id, naam, categorie, aantal, opmerking)
    print("Materiaal aangepast.")


def verwijder_materiaal():
    materiaal = kies_materiaal()
    if materiaal is None:
        return
    print(materiaal)
    if input("Zeker verwijderen? (j/n): ").strip().lower() != "j":
        print("Niet verwijderd.")
        return
    db.verwijder_materiaal(materiaal.id)
    print("Materiaal verwijderd.")


def registreer_uit():
    materiaal = kies_materiaal()
    if materiaal is None:
        return
    beschikbaar = db.get_beschikbaar(materiaal.id)
    print(f"{materiaal} | beschikbaar: {beschikbaar}")
    if beschikbaar == 0:
        print("Er is niets beschikbaar.")
        return
    groep = kies_groep()
    aantal = vraag_getal("Aantal: ", minimum=1, maximum=beschikbaar)
    datum = vraag_datum("Datum meegenomen")
    opmerking = vraag_tekst("Opmerking (optioneel): ", verplicht=False)
    db.registreer_uit(materiaal.id, groep, aantal, datum, opmerking)
    print("Registratie opgeslagen.")


def registreer_terug():
    open_registraties = db.get_niet_terug()
    if not open_registraties:
        print("Alles is al terug!")
        return
    for gebruik, naam in open_registraties:
        print(f"{naam:<18} | {gebruik}")
    gebruik_id = vraag_getal("Id van de registratie: ", minimum=1)
    datum = vraag_datum("Datum teruggebracht")
    opmerking = vraag_tekst("Opmerking (optioneel): ", verplicht=False)
    if db.registreer_terug(gebruik_id, datum, opmerking):
        print("Als teruggebracht geregistreerd.")
    else:
        print("Registratie niet gevonden of al terug.")


MENU = {
    "1": ("Alle materiaal tonen", toon_alle_materiaal),
    "2": ("Materiaal zoeken op naam", zoek_op_naam),
    "3": ("Wat is nog niet terug?", toon_niet_terug),
    "4": ("Wat heeft een groep nog?", toon_niet_terug_per_groep),
    "5": ("Geschiedenis van één materiaal", toon_geschiedenis),
    "6": ("Rapport maken (CSV)", maak_rapport),
    "7": ("Materiaal toevoegen", nieuw_materiaal),
    "8": ("Materiaal aanpassen", pas_materiaal_aan),
    "9": ("Materiaal verwijderen", verwijder_materiaal),
    "10": ("Materiaal meenemen (registreren)", registreer_uit),
    "11": ("Materiaal terugbrengen (registreren)", registreer_terug),
}


def start():
    """Toont het hoofdmenu tot de gebruiker stopt."""
    print("=== Materiaalkot Chiro ===")
    while True:
        print()
        for sleutel, (tekst, _) in MENU.items():
            print(f"{sleutel}. {tekst}")
        print("0. Stoppen")
        keuze = input("Je keuze: ").strip()

        if keuze == "0":
            print("Tot ziens!")
            break
        if keuze not in MENU:
            print("Ongeldige keuze.")
            continue
        try:
            MENU[keuze][1]()
        except (ValueError, sqlite3.Error) as fout:
            print(f"Fout: {fout}")