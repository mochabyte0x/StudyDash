"""
DashboardService – Geschäftslogik-Schicht.

Enthält alle Berechnungen für das Dashboard (GPA, ECTS, Trends).
Zustandslos: Der Studiengang wird als Parameter übergeben,
nicht als interner Zustand gespeichert (Tutor-Feedback Phase 2:
zustandslose Gestaltung für bessere Testbarkeit und Wiederverwendbarkeit).
"""

from models.studiengang import Studiengang
from models.semester import Semester


class DashboardService:
    """Zustandsloser Service für alle Dashboard-Berechnungen."""

    def get_kpis(self, sg: Studiengang) -> dict:
        """
        Berechnet die vier Haupt-KPIs für die Dashboard-Kacheln.

        Args:
            sg: Der aktuelle Studiengang.

        Returns:
            Dictionary mit gpa, completed_ects, target_ects,
            progress_pct und remaining_semester.
        """
        total_semesters   = sg.target_duration_years * 2
        done_semesters    = sum(1 for s in sg.semester if s.is_completed())
        remaining         = max(0, total_semesters - done_semesters)

        return {
            "gpa":               sg.overall_gpa,
            "target_gpa":        sg.target_gpa,
            "completed_ects":    sg.completed_ects,
            "target_ects":       sg.target_total_ects,
            "progress_pct":      sg.progress_pct,
            "remaining_semester":remaining,
            "total_semester":    total_semesters,
            "done_semester":     done_semesters,
        }

    def get_module_table(self, sg: Studiengang) -> list[dict]:
        """
        Erstellt eine flache Liste aller Module für die Dashboard-Tabelle.

        Args:
            sg: Der aktuelle Studiengang.

        Returns:
            Liste von Dictionaries mit Semester, Modul, ECTS, Note, Status.
        """
        rows = []
        for sem in sg.semester:
            for mod in sem.module:
                rows.append({
                    "Semester": f"Sem. {sem.number} – {sem.name}",
                    "Modul":    mod.name,
                    "ECTS":     mod.ects,
                    "Note":     f"{mod.grade:.1f}" if mod.grade is not None else "—",
                    "Status":   mod.status.value,
                })
        return rows

    def get_grade_trend(self, sg: Studiengang) -> list[dict]:
        """
        Berechnet den Notenverlauf pro Semester für das Balkendiagramm.

        Args:
            sg: Der aktuelle Studiengang.

        Returns:
            Liste von Dictionaries mit Semester-Label und Durchschnittsnote.
            Nur Semester mit mindestens einer benoteten Prüfung enthalten.
        """
        trend = []
        for sem in sg.semester:
            avg = sem.avg_grade
            if avg is not None:
                trend.append({
                    "semester": f"Sem. {sem.number}",
                    "avg_grade": round(avg, 2),
                })
        return trend

    def get_ects_per_semester(self, sg: Studiengang) -> list[dict]:
        """
        ECTS-Übersicht pro Semester (gesamt vs. bestanden).

        Args:
            sg: Der aktuelle Studiengang.

        Returns:
            Liste von Dictionaries mit Semester-Label, gesamt und bestanden.
        """
        return [
            {
                "semester":  f"Sem. {sem.number}",
                "gesamt":    sem.total_ects,
                "bestanden": sem.completed_ects,
            }
            for sem in sg.semester
        ]
