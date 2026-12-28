CREATE TABLE IF NOT EXISTS materiaal (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    naam          TEXT    NOT NULL,
    categorie     TEXT    NOT NULL,
    aantal_totaal INTEGER NOT NULL CHECK (aantal_totaal >= 0),
    opmerking     TEXT
);

CREATE TABLE IF NOT EXISTS gebruik (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    materiaal_id INTEGER NOT NULL,
    groep        TEXT    NOT NULL,
    aantal       INTEGER NOT NULL CHECK (aantal > 0),
    datum_uit    TEXT    NOT NULL,
    datum_terug  TEXT,
    opmerking    TEXT,
    FOREIGN KEY (materiaal_id) REFERENCES materiaal (id)
);
