"""
Prüfungsleistung – Entity-Klasse.

Repräsentiert die zu einem Modul gehörende Prüfung.
'passed' ist ein abgeleitetes Attribut (nicht gespeichert),
das sich direkt aus 'grade' ergibt (Tutor-Feedback Phase 1).
"""

from __future__ import annotations
from models.study_entity import StudyEntity
from models.enums import PruefungsTyp


class Pruefungsleistung(StudyEntity):
    """Prüfungsleistung zu einem Modul (Klausur, Hausarbeit oder Portfolio)."""

    def __init__(self, ptype: PruefungsTyp, grade: float) -> None:
        """
        Args:
            ptype: Art der Prüfung (PruefungsTyp-Enum).
            grade: Note auf der deutschen Skala (1.0 – 5.0).
        """
        self._type  = ptype
        self._grade = grade

    @property
    def type(self) -> PruefungsTyp:
        """Art der Prüfungsleistung."""
        return self._type

    @property
    def grade(self) -> float:
        """Erzielte Note (1.0 = beste, 5.0 = nicht bestanden)."""
        return self._grade

    @property
    def passed(self) -> bool:
        """
        Abgeleitetes Attribut: Bestehensstatus.
        Wird nicht gespeichert – ergibt sich stets aus grade.
        """
        return self._grade <= 4.0

    # ── Serialisierung ────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        """Serialisiert die Prüfungsleistung für JSON-Speicherung."""
        return {
            "type":  self._type.value,
            "grade": self._grade,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Pruefungsleistung":
        """Rekonstruiert eine Prüfungsleistung aus einem Dictionary."""
        return cls(
            ptype=PruefungsTyp(d["type"]),
            grade=float(d["grade"]),
        )

    def __repr__(self) -> str:
        return (f"Pruefungsleistung(type={self._type.value}, "
                f"grade={self._grade}, passed={self.passed})")
