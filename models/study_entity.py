"""
Abstrakte Basisklasse für alle Entity-Klassen.

Erzwingt eine einheitliche JSON-Serialisierungsschnittstelle
für alle Domain-Objekte (to_dict / from_dict).
"""

from abc import ABC, abstractmethod


class StudyEntity(ABC):
    """Abstrakte Basis für alle persistierbaren Studiums-Objekte."""

    @abstractmethod
    def to_dict(self) -> dict:
        """Serialisiert das Objekt in ein JSON-kompatibles Dictionary."""
        ...

    @classmethod
    @abstractmethod
    def from_dict(cls, d: dict) -> "StudyEntity":
        """
        Rekonstruiert ein Objekt aus einem Dictionary.

        Jede Entity-Klasse ist selbst verantwortlich für die vollständige
        Rekonstruktion inkl. verschachtelter Kindobjekte (Tutor-Feedback Phase 2).
        """
        ...
