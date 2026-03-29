"""
Semester – Entity-Klasse.

Repräsentiert ein Semester im Studiengang.
Kapselt eine Liste von Modulen (Komposition 0..*).
Listen werden nur als Kopie exponiert (Tutor-Feedback Phase 2).
"""

from __future__ import annotations
from models.study_entity import StudyEntity
from models.modul import Modul


class Semester(StudyEntity):
    """Ein Semester mit zugeordneten Modulen."""

    def __init__(self, number: int, name: str) -> None:
        """
        Args:
            number: Semesternummer (1-basiert).
            name:   Bezeichnung z.B. 'Wintersemester 2024/25'.
        """
        self._number  = number
        self._name    = name
        self._module: list[Modul] = []

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def number(self) -> int:
        return self._number

    @property
    def name(self) -> str:
        return self._name

    @property
    def module(self) -> list[Modul]:
        """
        Gibt eine Kopie der Modulliste zurück.
        Verhindert unkontrollierte externe Manipulation der internen Liste
        (Tutor-Feedback Phase 2: Kapselung auf 1:n-Beziehungen übertragen).
        """
        return list(self._module)

    @property
    def avg_grade(self) -> float | None:
        """
        Gewichteter Notendurchschnitt aller bestandenen/nicht-bestandenen
        Module im Semester. None wenn noch keine Prüfungen abgelegt.
        """
        graded = [m for m in self._module if m.grade is not None]
        if not graded:
            return None
        total_ects  = sum(m.ects for m in graded)
        if total_ects == 0:
            return None
        return sum(m.grade * m.ects for m in graded) / total_ects

    @property
    def total_ects(self) -> int:
        """Gesamte ECTS-Punkte des Semesters."""
        return sum(m.ects for m in self._module)

    @property
    def completed_ects(self) -> int:
        """Bestandene ECTS-Punkte des Semesters."""
        return sum(m.ects for m in self._module if m.passed)

    # ── Mutation ──────────────────────────────────────────────────────────────

    def add_modul(self, modul: Modul) -> None:
        """
        Fügt ein Modul zum Semester hinzu.

        Args:
            modul: Das hinzuzufügende Modul-Objekt.
        """
        self._module.append(modul)

    def is_completed(self) -> bool:
        """True wenn alle Module des Semesters bestanden sind."""
        return (len(self._module) > 0
                and all(m.passed for m in self._module))

    # ── Serialisierung ────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        """Serialisiert das Semester inkl. aller Module."""
        return {
            "number":  self._number,
            "name":    self._name,
            "module":  [m.to_dict() for m in self._module],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Semester":
        """
        Rekonstruiert ein Semester aus einem Dictionary.
        Alle verschachtelten Module werden vollständig rekonstruiert.
        """
        sem = cls(number=int(d["number"]), name=d["name"])
        for md in d.get("module", []):
            sem.add_modul(Modul.from_dict(md))
        return sem

    def __repr__(self) -> str:
        return (f"Semester(number={self._number}, name='{self._name}', "
                f"module={len(self._module)})")
