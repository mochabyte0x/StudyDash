"""
StudiengangRepository – Datenpersistenz via JSON.

Kapselt die gesamte Datei-I/O. Nur diese Klasse liest und schreibt
JSON-Dateien. Alle anderen Klassen sind vollständig dateisystem-unabhängig.
"""

import json
from pathlib import Path
from models.studiengang import Studiengang


class StudiengangRepository:
    """Persistiert einen Studiengang als JSON-Datei und lädt ihn wieder."""

    DEFAULT_PATH = Path("data/studiengang.json")

    def __init__(self, filepath: Path = DEFAULT_PATH) -> None:
        """
        Args:
            filepath: Pfad zur JSON-Datei. Wird bei Bedarf angelegt.
        """
        self._filepath = Path(filepath)
        self._filepath.parent.mkdir(parents=True, exist_ok=True)

    @property
    def filepath(self) -> Path:
        """Pfad zur aktuellen Datendatei."""
        return self._filepath

    def load(self) -> Studiengang:
        """
        Lädt den Studiengang aus der JSON-Datei.

        Returns:
            Vollständig rekonstruiertes Studiengang-Objekt.

        Raises:
            FileNotFoundError: Wenn keine Datendatei existiert.
        """
        if not self._filepath.exists():
            raise FileNotFoundError(
                f"Keine Datendatei gefunden: {self._filepath}\n"
                "Bitte zuerst einen Studiengang anlegen.")
        data = json.loads(self._filepath.read_text(encoding="utf-8"))
        return Studiengang.from_dict(data)

    def save(self, sg: Studiengang) -> None:
        """
        Speichert den Studiengang in die JSON-Datei.

        Args:
            sg: Das zu speichernde Studiengang-Objekt.
        """
        self._filepath.write_text(
            json.dumps(sg.to_dict(), indent=2, ensure_ascii=False),
            encoding="utf-8")

    def exists(self) -> bool:
        """True wenn bereits eine Datendatei vorhanden ist."""
        return self._filepath.exists()
