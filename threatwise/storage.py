"""Explicit opt-in, local-only SQLite history."""

from __future__ import annotations

import csv
import sqlite3
from contextlib import contextmanager
from io import StringIO
from pathlib import Path

from .models import Assessment


class HistoryStore:
    def __init__(self, path: str | Path = "data/threatwise.db") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute("""CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                input_type TEXT NOT NULL, content TEXT NOT NULL, risk TEXT NOT NULL,
                score INTEGER NOT NULL, category TEXT NOT NULL, evidence TEXT NOT NULL)""")

    @contextmanager
    def _connection(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def save(self, input_type: str, content: str, assessment: Assessment) -> None:
        evidence = " | ".join(assessment.evidence_labels())
        with self._connection() as connection:
            connection.execute("INSERT INTO scans (input_type, content, risk, score, category, evidence) VALUES (?, ?, ?, ?, ?, ?)", (input_type, content, assessment.risk.name, assessment.score, assessment.category, evidence))

    def recent(self, limit: int = 20) -> list[dict]:
        with self._connection() as connection:
            rows = connection.execute("SELECT created_at, input_type, risk, score, category FROM scans ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

    def summary(self) -> dict[str, int]:
        with self._connection() as connection:
            rows = connection.execute("SELECT risk, COUNT(*) AS total FROM scans GROUP BY risk").fetchall()
        result = {"LOW": 0, "MEDIUM": 0, "HIGH": 0}
        result.update({row["risk"]: row["total"] for row in rows})
        return result

    def export_csv(self) -> str:
        with self._connection() as connection:
            rows = connection.execute("SELECT created_at, input_type, content, risk, score, category, evidence FROM scans ORDER BY id DESC").fetchall()
        output = StringIO()
        fields = ["created_at", "input_type", "content", "risk", "score", "category", "evidence"]
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(dict(row) for row in rows)
        return output.getvalue()

    def clear(self) -> None:
        with self._connection() as connection:
            connection.execute("DELETE FROM scans")
