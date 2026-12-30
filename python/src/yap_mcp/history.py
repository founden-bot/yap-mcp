"""Read-only search over Yap desktop's local SQLite dictation history."""

from __future__ import annotations

import os
import sqlite3
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote

from .words import yap_data_dirs

DELIVERED_STATUSES = ("inserted", "sent", "copied")


def history_files() -> list[Path]:
    override = os.environ.get("YAP_HISTORY_FILE")
    if override:
        return [Path(override).expanduser()]
    return [d / "dictation-history" / "history.sqlite" for d in yap_data_dirs()]


def _best_history_file() -> Path | None:
    existing = [p for p in history_files() if p.exists()]
    if not existing:
        return None
    def _mtime(p: Path) -> float:
        latest = 0.0
        for candidate in (p, Path(f"{p}-wal"), Path(f"{p}-shm")):
            try:
                latest = max(latest, candidate.stat().st_mtime)
            except OSError:
                continue
        return latest
    existing.sort(key=_mtime, reverse=True)
    return existing[0]


def search_history(query: str | None = None, days: int = 7, limit: int = 20) -> dict[str, Any]:
    db_file = _best_history_file()
    if db_file is None:
        return {
            "error": (
                "No Yap dictation history was found on this computer. "
                "Install Yap from https://yapapp.cc/voice-coding (Mac or Windows), dictate anything, and it appears here."
            )
        }
    safe_days = max(1, min(int(days), 3650))
    safe_limit = max(1, min(int(limit), 200))
    since_ms = int((time.time() - safe_days * 86400) * 1000)

    words = [w for w in (query or "").strip().split() if w][:8]
    placeholders = ",".join("?" for _ in DELIVERED_STATUSES)
    clauses = [f"status IN ({placeholders})", "created_at >= ?"]
    params: list[Any] = [*DELIVERED_STATUSES, since_ms]
    for word in words:
        escaped = word.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        clauses.append("text LIKE ? ESCAPE '\\'")
        params.append(f"%{escaped}%")
    params.append(safe_limit)

    uri = f"file:{quote(str(db_file.resolve()))}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=5.0)
    try:
        conn.row_factory = sqlite3.Row
        sql = (
            "SELECT text, created_at, word_count FROM dictations "
            f"WHERE {' AND '.join(clauses)} ORDER BY created_at DESC LIMIT ?"
        )
        rows = [
            {
                "text": row["text"],
                "created_at": int(row["created_at"]),
                "word_count": int(row["word_count"]),
            }
            for row in conn.execute(sql, params).fetchall()
        ]
        return {"rows": rows, "file": str(db_file)}
    finally:
        conn.close()
