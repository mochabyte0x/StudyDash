"""
Enumerationen für das Study Dashboard.

Typsichere Wertebereiche für Modul-Status und Prüfungstyp,
als Ersatz für fehleranfällige Freitext-Strings (Phase-1-Feedback).
"""

from enum import Enum


class ModulStatus(Enum):
    """Status eines Moduls im Studienverlauf."""
    AUSSTEHEND      = "ausstehend"
    BESTANDEN       = "bestanden"
    NICHT_BESTANDEN = "nicht_bestanden"


class PruefungsTyp(Enum):
    """Art der Prüfungsleistung."""
    KLAUSUR    = "klausur"
    HAUSARBEIT = "hausarbeit"
    PORTFOLIO  = "portfolio"
