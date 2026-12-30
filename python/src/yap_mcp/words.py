"""Local custom vocabulary (Words) management for Yap desktop (Mac & Windows).

Reads and updates custom-words.json strictly on this computer using atomic 0600 writes
that preserve all existing entries, unrecognized fields, and all declined proposals.
Aborts without writing if an existing file cannot be read or parsed.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

MAX_WORD_LENGTH = 80


def clean_term(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).split()).strip()


def yap_data_dirs() -> list[Path]:
    home = Path.home()
    if sys.platform == "darwin":
        return [
            home / "Library" / "Application Support" / "Yap",
            home / "Library" / "Containers" / "cc.yapapp.mac" / "Data" / "Library" / "Application Support" / "Yap",
        ]
    if sys.platform == "win32":
        appdata = Path(os.environ.get("APPDATA") or (home / "AppData" / "Roaming"))
        return [appdata / "Yap"]
    xdg = Path(os.environ.get("XDG_CONFIG_HOME") or (home / ".config"))
    return [xdg / "Yap"]


def _dir_mtime(directory: Path) -> float:
    latest = 0.0
    candidates = [
        directory / "custom-words.json",
        directory / "dictation-history" / "history.sqlite",
        directory / "dictation-history" / "history.sqlite-wal",
        directory / "dictation-history" / "history.sqlite-shm",
        directory,
    ]
    for path in candidates:
        try:
            mtime = path.stat().st_mtime
            if mtime > latest:
                latest = mtime
        except OSError:
            continue
    return latest


def resolve_words_file() -> Path | None:
    override = os.environ.get("YAP_WORDS_FILE")
    if override:
        return Path(override).expanduser()
    existing = [d for d in yap_data_dirs() if d.exists()]
    if not existing:
        return None
    existing.sort(key=_dir_mtime, reverse=True)
    return existing[0] / "custom-words.json"


def _read_store(file_path: Path) -> dict[str, Any]:
    if not file_path.exists():
        return {"extra": {}, "words": [], "declined": []}
    raw_text = file_path.read_text(encoding="utf-8")
    if not raw_text.strip():
        raise ValueError("Existing custom-words.json is empty; aborting to prevent vocabulary loss.")
    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Existing custom-words.json contains invalid JSON ({exc}); aborting to prevent vocabulary loss."
        ) from exc
    if not isinstance(parsed, dict):
        raise ValueError("Existing custom-words.json must contain a JSON object; aborting to prevent vocabulary loss.")
    if "words" in parsed and not isinstance(parsed["words"], list):
        raise ValueError("Existing custom-words.json has a non-list 'words' field; aborting.")
    if "declined" in parsed and not isinstance(parsed["declined"], list):
        raise ValueError("Existing custom-words.json has a non-list 'declined' field; aborting.")

    extra = {k: v for k, v in parsed.items() if k not in ("words", "declined")}
    words: list[dict[str, Any]] = []
    for idx, item in enumerate(parsed.get("words") or []):
        if not isinstance(item, dict) or not isinstance(item.get("word"), str):
            raise ValueError(f"Existing custom-words.json has an invalid word entry at index {idx}; aborting.")
        copied = dict(item)
        heard = item.get("heard")
        copied["heard"] = list(heard) if isinstance(heard, list) else []
        words.append(copied)

    declined = [dict(d) if isinstance(d, dict) else d for d in (parsed.get("declined") or [])]
    return {"extra": extra, "words": words, "declined": declined}


def _write_store_atomic(file_path: Path, store: dict[str, Any]) -> None:
    parent = file_path.parent
    parent.mkdir(parents=True, exist_ok=True)
    if sys.platform != "win32":
        try:
            os.chmod(parent, 0o700)
        except OSError:
            pass

    payload = {**store["extra"], "words": store["words"], "declined": store["declined"]}
    serialized = json.dumps(payload, ensure_ascii=False) + "\n"

    fd, tmp_name = tempfile.mkstemp(prefix=".custom-words.", suffix=".tmp", dir=str(parent))
    try:
        if sys.platform != "win32":
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(serialized)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, file_path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def list_custom_words() -> dict[str, Any]:
    file_path = resolve_words_file()
    if file_path is None:
        return {
            "error": (
                "No Yap installation was found on this computer. "
                "Install Yap for Mac or Windows from https://yapapp.cc/voice-coding to use local custom Words."
            )
        }
    store = _read_store(file_path)
    return {"words": store["words"], "file": str(file_path)}


def add_custom_words(entries: list[str | dict[str, Any]]) -> dict[str, Any]:
    file_path = resolve_words_file()
    if file_path is None:
        return {
            "error": (
                "No Yap installation was found on this computer. "
                "Install Yap for Mac or Windows from https://yapapp.cc/voice-coding to save local custom Words."
            )
        }
    store = _read_store(file_path)
    added: list[str] = []
    updated: list[str] = []
    skipped: list[str] = []

    for entry in entries:
        raw_word = entry if isinstance(entry, str) else entry.get("word")
        word = clean_term(raw_word)
        if not word or len(word) > MAX_WORD_LENGTH:
            skipped.append(word or "(empty)")
            continue
        raw_heard = [] if isinstance(entry, str) else (entry.get("heard") or [])
        heard: list[str] = []
        seen_heard: set[str] = set()
        for h in raw_heard:
            ch = clean_term(h)
            if ch and len(ch) <= MAX_WORD_LENGTH and ch.lower() != word.lower() and ch.lower() not in seen_heard:
                seen_heard.add(ch.lower())
                heard.append(ch)

        match_idx = next(
            (i for i, item in enumerate(store["words"]) if item["word"].lower() == word.lower()),
            -1,
        )
        if match_idx >= 0:
            existing = store["words"][match_idx]
            changed = False
            existing_heard_lower = {str(x).lower() for x in existing.get("heard", [])}
            for h in heard:
                if h.lower() not in existing_heard_lower:
                    existing.setdefault("heard", []).append(h)
                    existing_heard_lower.add(h.lower())
                    changed = True
            if changed:
                updated.append(existing["word"])
            else:
                skipped.append(existing["word"])
        else:
            store["words"].append({"word": word, "heard": heard})
            added.append(word)

    if added or updated:
        _write_store_atomic(file_path, store)

    return {
        "added": added,
        "updated": updated,
        "skipped": skipped,
        "total": len(store["words"]),
        "file": str(file_path),
    }
