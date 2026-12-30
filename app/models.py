"""Domeinklassen Materiaal en Gebruik."""

# Vaste lijst van leidingsgroepen (geen aparte tabel)
GROEPEN = ["Sloebers", "Speelclub", "Rakwi's", "Tito's", "Keti's", "Aspi's"]


class Materiaal:
    """Een soort materiaal in het materiaalkot."""

    def __init__(self, id, naam, categorie, aantal_totaal, opmerking=None):
        self.id = id
        self.naam = naam
        self.categorie = categorie
        self.aantal_totaal = aantal_totaal
        self.opmerking = opmerking

    @classmethod
    def van_rij(cls, rij):
        """Maakt een Materiaal uit een databaserij."""
        return cls(
            id=rij["id"],
            naam=rij["naam"],
            categorie=rij["categorie"],
            aantal_totaal=rij["aantal_totaal"],
            opmerking=rij["opmerking"],
        )

    def __str__(self):
        return f"{self.id:>3} | {self.naam:<18} | {self.categorie:<8} | {self.aantal_totaal} stuks"


class Gebruik:
    """Een registratie dat een groep materiaal heeft meegenomen."""

    def __init__(self, id, materiaal_id, groep, aantal, datum_uit,
                 datum_terug=None, opmerking=None):
        if groep not in GROEPEN:
            raise ValueError(f"Onbekende groep: {groep}")
        if aantal <= 0:
            raise ValueError("Het aantal moet groter zijn dan 0.")
        self.id = id
        self.materiaal_id = materiaal_id
        self.groep = groep
        self.aantal = aantal
        self.datum_uit = datum_uit
        self.datum_terug = datum_terug
        self.opmerking = opmerking

    @classmethod
    def van_rij(cls, rij):
        """Maakt een Gebruik uit een databaserij."""
        return cls(
            id=rij["id"],
            materiaal_id=rij["materiaal_id"],
            groep=rij["groep"],
            aantal=rij["aantal"],
            datum_uit=rij["datum_uit"],
            datum_terug=rij["datum_terug"],
            opmerking=rij["opmerking"],
        )

    @property
    def is_terug(self):
        """True als het materiaal al terug is."""
        return self.datum_terug is not None

    def __str__(self):
        status = f"terug op {self.datum_terug}" if self.is_terug else "NOG NIET TERUG"
        return f"{self.id:>3} | {self.groep:<10} | {self.aantal} stuk(s) | uit op {self.datum_uit} | {status}"