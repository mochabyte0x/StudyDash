"""
Modul – Entity-Klasse.

Repräsentiert ein Studienmodul innerhalb eines Semesters.
Kapselt eine optionale Prüfungsleistung (Komposition 0..1).
Interne Listen werden nur als Kopie nach außen gegeben (Tutor-Feedback Phase 2).
"""

from __future__ import annotations
from models.study_entity import StudyEntity
from models.enums import ModulStatus, PruefungsTyp
from models.pruefungsleistung import Pruefungsleistung


class Modul(StudyEntity):
    """Ein Studienmodul mit optionaler Prüfungsleistung."""

    def __init__(self, name: str, ects: int) -> None:
        """
        Args:
            name: Bezeichnung des Moduls.
            ects: ECTS-Punkte des Moduls.
        """
        self._name              = name
        self._ects              = ects
        self._status            = ModulStatus.AUSSTEHEND
        self._pruefungsleistung: Pruefungsleistung | None = None

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def name(self) -> str:
        return self._name

    @property
    def ects(self) -> int:
        return self._ects

    @property
    def status(self) -> ModulStatus:
        return self._status

    @property
    def pruefungsleistung(self) -> Pruefungsleistung | None:
        """Gibt die Prüfungsleistung zurück oder None wenn noch nicht geprüft."""
        return self._pruefungsleistung

    @property
    def grade(self) -> float | None:
        """Note aus der Prüfungsleistung oder None wenn ausstehend."""
        return self._pruefungsleistung.grade if self._pruefungsleistung else None

    @property
    def passed(self) -> bool:
        """True wenn Prüfung abgelegt und bestanden."""
        return (self._pruefungsleistung is not None
                and self._pruefungsleistung.passed)

    # ── Mutation ──────────────────────────────────────────────────────────────

    def set_pruefungsleistung(self, pl: Pruefungsleistung) -> None:
        """
        Setzt die Prüfungsleistung und aktualisiert den Status automatisch.

        Args:
            pl: Die abgelegte Prüfungsleistung.
        """
        self._pruefungsleistung = pl
        self._status = (ModulStatus.BESTANDEN
                        if pl.passed else ModulStatus.NICHT_BESTANDEN)

    # ── Serialisierung ────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        """Serialisiert das Modul inkl. Prüfungsleistung für JSON-Speicherung."""
        return {
            "name":              self._name,
            "ects":              self._ects,
            "status":            self._status.value,
            "pruefungsleistung": (self._pruefungsleistung.to_dict()
                                  if self._pruefungsleistung else None),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Modul":
        """
        Rekonstruiert ein Modul aus einem Dictionary.
        Verschachtelte Pruefungsleistung wird vollständig rekonstruiert.
        """
        m = cls(name=d["name"], ects=int(d["ects"]))
        m._status = ModulStatus(d["status"])
        if d.get("pruefungsleistung"):
            m._pruefungsleistung = Pruefungsleistung.from_dict(
                d["pruefungsleistung"])
        return m

    def __repr__(self) -> str:
        return (f"Modul(name='{self._name}', ects={self._ects}, "
                f"status={self._status.value})")
