"""Zero-dependency stdio MCP (JSON-RPC 2.0) server for Yap offline dictation."""

from __future__ import annotations

import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .history import search_history
from .words import add_custom_words, list_custom_words

PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "search_dictations",
        "description": (
            "Search what the user dictated locally with the Yap desktop app (https://yapapp.cc) on this computer. "
            "Opens history.sqlite read-only and returns matching dictations newest first."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Words to look for (all must appear). Omit for latest dictations."},
                "days": {"type": "integer", "minimum": 1, "maximum": 3650, "description": "How many days back to search (default 7)."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 200, "description": "Maximum results to return (default 20)."},
            },
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "list_custom_words",
        "description": (
            "List the local custom vocabulary terms (Words) saved in the Yap desktop app on this computer "
            "(custom-words.json, read-only)."
        ),
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "add_custom_words",
        "description": (
            "Add one or more names, codebase identifiers, acronyms, or domain terms to Yap's local custom vocabulary "
            "(custom-words.json) on this computer using an atomic 0600 write. Nothing is uploaded."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["words"],
            "properties": {
                "words": {
                    "type": "array",
                    "minItems": 1,
                    "maxItems": 100,
                    "items": {
                        "type": "object",
                        "required": ["word"],
                        "properties": {
                            "word": {"type": "string", "minLength": 1, "maxLength": 80, "description": "Exact spelling Yap should output."},
                            "heard": {
                                "type": "array",
                                "items": {"type": "string", "minLength": 1, "maxLength": 80},
                                "description": "Optional misheard spellings to rewrite to this word.",
                            },
                        },
                    },
                }
            },
        },
        "annotations": {"readOnlyHint": False, "idempotentHint": True, "openWorldHint": False},
    },
    {
        "name": "transcribe_audio",
        "description": (
            "Transcribe a local audio or video file on this computer using Yap's on-device NVIDIA Parakeet TDT v3 engine "
            "via @yapapp-cc/yap-mcp (25 European languages, zero cloud upload, zero API key)."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["path"],
            "properties": {
                "path": {"type": "string", "description": "Absolute path to a local audio or video file (~ allowed)."},
                "timestamps": {"type": "boolean", "description": "Prefix passages with start times (default false)."},
            },
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
]


def _text_result(text: str, is_error: bool = False) -> dict[str, Any]:
    res: dict[str, Any] = {"content": [{"type": "text", "text": text}]}
    if is_error:
        res["isError"] = True
    return res


def transcribe_via_node(file_path: str, timestamps: bool = False) -> dict[str, Any]:
    resolved = Path(file_path).expanduser().resolve()
    if not resolved.exists():
        return _text_result(f"No audio file found at {resolved}", is_error=True)
    npx_bin = shutil.which("npx")
    if not npx_bin:
        return _text_result(
            "Local file transcription requires Node.js 20+ (npx -y @yapapp-cc/yap-mcp) or the Yap desktop app "
            "(https://yapapp.cc/voice-coding) or free browser-local transcriber (https://yapapp.cc/audio-to-text).",
            is_error=True,
        )
    cmd = [npx_bin, "-y", "-p", "@yapapp-cc/yap-mcp", "yap-transcribe", str(resolved)]
    if timestamps:
        cmd.append("--timestamps")
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "Transcription failed").strip()
        return _text_result(err, is_error=True)
    return _text_result((proc.stdout or "").strip() or "No speech was found in the audio file.")


def handle_tool_call(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    try:
        if name == "search_dictations":
            result = search_history(
                query=arguments.get("query"),
                days=arguments.get("days", 7),
                limit=arguments.get("limit", 20),
            )
            if "error" in result:
                return _text_result(result["error"])
            rows = result["rows"]
            if not rows:
                q = arguments.get("query")
                days = arguments.get("days", 7)
                msg = f'No dictation in the last {days} days contains "{q}".' if q else f"No dictations in the last {days} days."
                return _text_result(msg)
            lines = []
            for r in rows:
                dt = datetime.datetime.fromtimestamp(r["created_at"] / 1000.0, tz=datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
                lines.append(f"{dt} ({r['word_count']} words)\n{r['text']}")
            return _text_result("\n\n".join(lines))

        if name == "list_custom_words":
            result = list_custom_words()
            if "error" in result:
                return _text_result(result["error"])
            words = result["words"]
            if not words:
                return _text_result("Yap has no custom words saved on this computer yet.")
            lines = [
                f"{w['word']} (heard as: {', '.join(w['heard'])})" if w.get("heard") else w["word"]
                for w in words
            ]
            return _text_result("\n".join(lines))

        if name == "add_custom_words":
            entries = arguments.get("words") or []
            if not isinstance(entries, list) or not entries:
                return _text_result("Provide a non-empty 'words' array.", is_error=True)
            result = add_custom_words(entries)
            if "error" in result:
                return _text_result(result["error"])
            parts = []
            if result["added"]:
                parts.append(f"Added {len(result['added'])}: {', '.join(result['added'])}")
            if result["updated"]:
                parts.append(f"Updated {len(result['updated'])}: {', '.join(result['updated'])}")
            if result["skipped"]:
                parts.append(f"Already present or skipped ({len(result['skipped'])}): {', '.join(result['skipped'])}")
            return _text_result(f"{'. '.join(parts)}. Total custom words in Yap on this computer: {result['total']}.")

        if name == "transcribe_audio":
            path_arg = arguments.get("path")
            if not isinstance(path_arg, str) or not path_arg.strip():
                return _text_result("Provide a non-empty local file 'path'.", is_error=True)
            return transcribe_via_node(path_arg, timestamps=bool(arguments.get("timestamps", False)))

        return _text_result(f"Unknown tool: {name}", is_error=True)
    except Exception as exc:
        return _text_result(str(exc), is_error=True)


def handle_message(msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": params.get("protocolVersion") or PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "yap-mcp", "version": __version__},
                "instructions": (
                    "Yap searches local dictation history, manages local custom Words vocabulary (custom-words.json), "
                    "and transcribes local audio files on-device without uploading audio."
                ),
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        res = handle_tool_call(str(params.get("name") or ""), params.get("arguments") or {})
        return {"jsonrpc": "2.0", "id": msg_id, "result": res}
    if msg_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_message(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
