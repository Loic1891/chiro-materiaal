"""Het inlezen van de instellingen uit config.ini."""

import configparser
from pathlib import Path

# De projectmap is één niveau boven de map "app"
PROJECT_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = PROJECT_DIR / "config.ini"


def _lees_config():
    """Leest config.ini in en geeft een ConfigParser terug."""
    if not CONFIG_FILE.exists():
        raise FileNotFoundError(
            f"Instellingenbestand niet gevonden: {CONFIG_FILE}\n"
            "Kopieer config.example.ini naar config.ini en pas het aan."
        )
    config = configparser.ConfigParser()
    config.read(CONFIG_FILE, encoding="utf-8")
    return config


def _maak_absoluut(pad):
    """Zet een relatief pad om naar een pad vanaf de projectmap."""
    pad = Path(pad)
    if not pad.is_absolute():
        pad = PROJECT_DIR / pad
    return pad


def get_database_pad():
    """Geeft het pad naar de SQLite-database."""
    config = _lees_config()
    return _maak_absoluut(config["database"]["path"])


def get_export_map():
    """Geeft de map voor de rapporten en maakt die aan als ze nog niet bestaat."""
    config = _lees_config()
    map_pad = _maak_absoluut(config["export"]["folder"])
    map_pad.mkdir(parents=True, exist_ok=True)
    return map_pad