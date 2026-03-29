"""
Studiengang – Entity-Klasse (Wurzelobjekt).

Repräsentiert den gesamten Studiengang und ist das zentrale
Aggregationsobjekt für alle Semester, Module und Prüfungsleistungen.
"""

from __future__ import annotations
from models.study_entity import StudyEntity
from models.semester import Semester


class Studiengang(StudyEntity):
    """Gesamter Studiengang mit allen Semestern."""

    def __init__(self, name: str,
                 target_duration_years: int = 3,
                 target_gpa: float = 2.0) -> None:
        """
        Args:
            name:                   Bezeichnung des Studiengangs.
            target_duration_years:  Angestrebte Studiendauer in Jahren.
            target_gpa:             Angestrebter Notendurchschnitt (dt. Skala).
        """
        self._name                   = name
        self._target_duration_years  = target_duration_years
        self._target_gpa             = target_gpa
        self._semester: list[Semester] = []

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def name(self) -> str:
        return self._name

    @property
    def target_duration_years(self) -> int:
        return self._target_duration_years

    @property
    def target_gpa(self) -> float:
        return self._target_gpa

    @property
    def semester(self) -> list[Semester]:
        """
        Gibt eine Kopie der Semesterliste zurück.
        Verhindert unkontrollierte externe Manipulation.
        """
        return list(self._semester)

    @property
    def overall_gpa(self) -> float | None:
        """
        Gewichteter Gesamtdurchschnitt über alle benoteten Module.
        None wenn noch keine Prüfungen vorliegen.
        """
        all_modules = [m for sem in self._semester
                       for m in sem.module if m.grade is not None]
        if not all_modules:
            return None
        total_ects = sum(m.ects for m in all_modules)
        if total_ects == 0:
            return None
        return sum(m.grade * m.ects for m in all_modules) / total_ects

    @property
    def completed_ects(self) -> int:
        """Gesamt bestandene ECTS-Punkte im gesamten Studium."""
        return sum(sem.completed_ects for sem in self._semester)

    @property
    def total_ects(self) -> int:
        """Gesamt vorgesehene ECTS-Punkte im Studiengang."""
        return sum(sem.total_ects for sem in self._semester)

    @property
    def progress_pct(self) -> float:
        """Fortschritt in Prozent (bestandene / gesamt ECTS)."""
        total = self.total_ects
        return (self.completed_ects / total * 100) if total > 0 else 0.0

    @property
    def target_total_ects(self) -> int:
        """Angestrebte Gesamt-ECTS (210 für 3-jährigen Bachelor)."""
        return self._target_duration_years * 2 * 30  # 2 Sem/Jahr * 30 ECTS

    # ── Mutation ──────────────────────────────────────────────────────────────

    def add_semester(self, semester: Semester) -> None:
        """
        Fügt ein Semester zum Studiengang hinzu.

        Args:
            semester: Das hinzuzufügende Semester-Objekt.
        """
        self._semester.append(semester)

    # ── Serialisierung ────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        """Serialisiert den gesamten Studiengang inkl. aller Unterobjekte."""
        return {
            "name":                  self._name,
            "target_duration_years": self._target_duration_years,
            "target_gpa":            self._target_gpa,
            "semester":              [s.to_dict() for s in self._semester],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Studiengang":
        """
        Rekonstruiert einen vollständigen Studiengang aus einem Dictionary.
        Alle Semester, Module und Prüfungsleistungen werden verschachtelt
        rekonstruiert (Tutor-Feedback Phase 2: from_dict vollständig ausarbeiten).
        """
        sg = cls(
            name=d["name"],
            target_duration_years=int(d.get("target_duration_years", 3)),
            target_gpa=float(d.get("target_gpa", 2.0)),
        )
        for sd in d.get("semester", []):
            sg.add_semester(Semester.from_dict(sd))
        return sg

    def __repr__(self) -> str:
        return (f"Studiengang(name='{self._name}', "
                f"semester={len(self._semester)}, "
                f"completed_ects={self.completed_ects})")
