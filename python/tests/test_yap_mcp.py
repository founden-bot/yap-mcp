"""Unit and stdio protocol tests for yap-mcp."""

from __future__ import annotations

import json
import os
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from yap_mcp.history import search_history
from yap_mcp.words import add_custom_words, list_custom_words


class TestYapMcp(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.work = Path(self.tmp.name)
        self.words_file = self.work / "custom-words.json"
        self.history_file = self.work / "history.sqlite"
        os.environ["YAP_WORDS_FILE"] = str(self.words_file)
        os.environ["YAP_HISTORY_FILE"] = str(self.history_file)

        conn = sqlite3.connect(self.history_file)
        conn.execute(
            "CREATE TABLE dictations (id TEXT PRIMARY KEY, text TEXT NOT NULL, created_at INTEGER NOT NULL, "
            "status TEXT NOT NULL, word_count INTEGER NOT NULL DEFAULT 0)"
        )
        now_ms = int(time.time() * 1000)
        conn.execute(
            "INSERT INTO dictations VALUES (?, ?, ?, ?, ?)",
            ("1", "Remind me to send the quarterly budget to Dana.", now_ms - 3600_000, "inserted", 9),
        )
        conn.execute(
            "INSERT INTO dictations VALUES (?, ?, ?, ?, ?)",
            ("2", "Discarded test budget.", now_ms - 1800_000, "discarded", 3),
        )
        conn.execute(
            "INSERT INTO dictations VALUES (?, ?, ?, ?, ?)",
            ("3", "Old budget note.", now_ms - 40 * 86400_000, "copied", 3),
        )
        conn.commit()
        conn.close()

    def tearDown(self) -> None:
        os.environ.pop("YAP_WORDS_FILE", None)
        os.environ.pop("YAP_HISTORY_FILE", None)
        self.tmp.cleanup()

    def test_words_preserves_unknown_fields_and_large_declined(self) -> None:
        declined = [{"word": f"d{i}", "heard": f"h{i}", "extra": i} for i in range(2500)]
        self.words_file.write_text(
            json.dumps(
                {
                    "schemaVersion": 2,
                    "customMeta": {"origin": "desktop"},
                    "words": [{"word": "Parakeet", "heard": ["para keet"], "note": "keep"}],
                    "declined": declined,
                }
            )
            + "\n",
            encoding="utf-8",
        )
        res = add_custom_words(
            [
                {"word": "SupabaseClient", "heard": ["super base client"]},
                {"word": "parakeet", "heard": ["pair a keet"]},
            ]
        )
        self.assertEqual(res["added"], ["SupabaseClient"])
        self.assertEqual(res["updated"], ["Parakeet"])
        self.assertEqual(res["total"], 2)

        saved = json.loads(self.words_file.read_text(encoding="utf-8"))
        self.assertEqual(saved["schemaVersion"], 2)
        self.assertEqual(saved["customMeta"]["origin"], "desktop")
        self.assertEqual(saved["words"][0]["note"], "keep")
        self.assertEqual(len(saved["declined"]), 2500)
        self.assertEqual(saved["declined"][2499]["extra"], 2499)
        if sys.platform != "win32":
            self.assertEqual(stat.S_IMODE(self.words_file.stat().st_mode), 0o600)

    def test_words_aborts_on_malformed_or_empty_existing_file(self) -> None:
        self.words_file.write_text("{broken json", encoding="utf-8")
        with self.assertRaises(ValueError):
            add_custom_words(["Nextcloud"])
        self.assertEqual(self.words_file.read_text(encoding="utf-8"), "{broken json")

        self.words_file.write_text("   ", encoding="utf-8")
        with self.assertRaises(ValueError):
            list_custom_words()

    def test_history_search_filters_status_and_days(self) -> None:
        res = search_history(query="budget", days=7)
        self.assertEqual(len(res["rows"]), 1)
        self.assertIn("quarterly budget", res["rows"][0]["text"])

        res_old = search_history(query="budget", days=60)
        self.assertEqual(len(res_old["rows"]), 2)

    def test_mcp_stdio_roundtrip(self) -> None:
        self.words_file.write_text(json.dumps({"words": [{"word": "Kowalczyk", "heard": []}], "declined": []}), encoding="utf-8")
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "list_custom_words", "arguments": {}}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "add_custom_words", "arguments": {"words": [{"word": "DSGVO", "heard": ["DSG"]}]}}},
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "search_dictations", "arguments": {"query": "quarterly"}}},
        ]
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
        proc = subprocess.run(
            [sys.executable, "-m", "yap_mcp.cli", "serve"],
            input="\n".join(json.dumps(r) for r in requests) + "\n",
            capture_output=True,
            text=True,
            env=env,
            timeout=15,
            check=True,
        )
        responses = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
        self.assertEqual(len(responses), 5)
        self.assertEqual(responses[0]["result"]["serverInfo"]["name"], "yap-mcp")
        tool_names = sorted(t["name"] for t in responses[1]["result"]["tools"])
        self.assertEqual(tool_names, ["add_custom_words", "list_custom_words", "search_dictations", "transcribe_audio"])
        self.assertIn("Kowalczyk", responses[2]["result"]["content"][0]["text"])
        self.assertIn("Added 1: DSGVO", responses[3]["result"]["content"][0]["text"])
        self.assertIn("quarterly budget to Dana", responses[4]["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
