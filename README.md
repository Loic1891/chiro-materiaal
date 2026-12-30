# Materiaalregistratie Chiro

Een applicatie om bij te houden welke leidingsgroep welk
materiaal uit het materiaalkot heeft meegenomen. Zo is altijd duidelijk wie
wat heeft, en kan materiaal dat niet teruggebracht werd snel worden opgespoord.

Gemaakt als opdracht voor Programming in Python

## Functionaliteiten

Opzoekingen:
- alle materiaal tonen, met het aantal dat nog beschikbaar is
- materiaal zoeken op naam
- tonen wat nog niet teruggebracht is (voor alle groepen of voor één groep)
- de geschiedenis van één stuk materiaal bekijken

Wijzigingen:
- materiaal toevoegen, aanpassen en verwijderen
- registreren dat een groep materiaal meeneemt (met controle op het beschikbare aantal)
- registreren dat materiaal teruggebracht werd

Rapporten (CSV, te openen in Excel):
- overzicht van materiaal dat nog niet terug is (alle groepen of één groep)
- voorraadoverzicht: totaal, buiten en beschikbaar per materiaal

De leidingsgroepen zijn Sloebers, Speelclub, Rakwi's, Tito's, Keti's en Aspi's.
Deze vaste lijst staat in `app/models.py`.

## Projectstructuur

    chiro-materiaal/
    ├── main.py                 startpunt van de applicatie
    ├── config.example.ini      voorbeeld van het instellingenbestand
    ├── requirements.txt
    ├── sql/
    │   ├── schema.sql          aanmaken van de tabellen
    │   └── testdata.sql        voorbeeldgegevens
    └── app/
        ├── config.py           instellingen inlezen
        ├── models.py           klassen Materiaal en Gebruik
        ├── database.py         SQLite: opzoekingen en wijzigingen
        ├── report.py           CSV-rapporten
        └── cli.py              menu en invoer in de terminal

## Database

De applicatie gebruikt een SQLite-database met twee tabellen:

- `materiaal`: id, naam, categorie, aantal_totaal, opmerking
- `gebruik`: id, materiaal_id (vreemde sleutel naar `materiaal`), groep, aantal,
  datum_uit, datum_terug, opmerking

Is `datum_terug` leeg, dan is het materiaal nog niet terug. Datums worden
bewaard als tekst in het formaat `JJJJ-MM-DD`.

## Installatie

Vereist: Python en Git.

1. Kloon de repository en ga naar de map:

       git clone [https://github.com/Loic1891/chiro-materiaal.git]
       cd chiro-materiaal

2. Maak een virtuele omgeving en activeer ze:

       python -m venv venv
       venv\Scripts\activate          (Windows)

3. Installeer de packages:

       pip install -r requirements.txt

4. Maak het instellingenbestand (zie hieronder).
5. Zorg voor een database (zie hieronder).
6. Start de applicatie:

       python main.py

## Instellingenbestand

Kopieer `config.example.ini` naar `config.ini`. Het bestand `config.ini` zit
bewust niet in Git, omdat het lokale paden bevat.

    [database]
    path = chiro_materiaal.db

    [export]
    folder = exports

- `path`: locatie van de SQLite-database. Een relatief pad is relatief ten
  opzichte van de projectmap, een absoluut pad mag ook.
- `folder`: map waarin de CSV-rapporten komen. Wordt aangemaakt als ze nog niet bestaat.

## Database plaatsen

De database zelf zit niet in Git. Er zijn twee manieren om eraan te komen:

- Gebruik de voorbeelddatabase `chiro_materiaal.db` die via Toledo is ingeleverd
  en zet ze op de plaats die in `config.ini` staat (standaard: de projectmap).
- Of maak een nieuwe database met de scripts in `sql/`:

      python -c "import sqlite3; c = sqlite3.connect('chiro_materiaal.db'); c.executescript(open('sql/schema.sql', encoding='utf-8').read()); c.executescript(open('sql/testdata.sql', encoding='utf-8').read()); c.close()"

  Voer dit maar één keer uit, anders staan de testgegevens dubbel in de database.

## Gebruik

Na `python main.py` verschijnt een menu. Typ het nummer van een keuze en druk
op Enter. Met `0` stopt de applicatie. De rapporten komen in de map `exports`,
met de datum van vandaag in de bestandsnaam.