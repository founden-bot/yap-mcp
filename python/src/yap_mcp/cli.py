"""CLI entrypoint for yap-mcp (stdio MCP server + local Yap Words and history CLI)."""

from __future__ import annotations

import argparse
import datetime
import sys

from . import __version__
from .history import search_history
from .server import serve_stdio, transcribe_via_node
from .words import add_custom_words, list_custom_words


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="yap-mcp",
        description="Private, on-device MCP server and CLI for Yap offline dictation (https://yapapp.cc/mcp).",
    )
    parser.add_argument("--version", action="version", version=f"yap-mcp {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("serve", help="Run the stdio MCP server (default when invoked without subcommands).")

    hist = sub.add_parser("history", help="Search local Yap dictation history (read-only).")
    hist.add_argument("--query", "-q", default="", help="Words to filter by.")
    hist.add_argument("--days", "-d", type=int, default=7, help="Days back to search (default 7).")
    hist.add_argument("--limit", "-n", type=int, default=20, help="Max results (default 20).")

    words_parser = sub.add_parser("words", help="Inspect or update local Yap Custom Words.")
    words_sub = words_parser.add_subparsers(dest="words_cmd", required=True)
    words_sub.add_parser("list", help="List saved local Custom Words.")
    words_add = words_sub.add_parser("add", help="Add one or more Custom Words locally (atomic 0600 write).")
    words_add.add_argument("terms", nargs="+", help="Words or codebase identifiers to add.")
    words_add.add_argument("--heard", action="append", default=[], help="Optional misheard spelling (when adding 1 term).")

    trans = sub.add_parser("transcribe", help="Transcribe a local audio/video file on-device.")
    trans.add_argument("path", help="Local audio or video file path.")
    trans.add_argument("--timestamps", action="store_true", help="Include start-time stamps.")

    args = parser.parse_args(argv)

    if args.command in (None, "serve"):
        serve_stdio()
        return 0

    if args.command == "history":
        result = search_history(query=args.query or None, days=args.days, limit=args.limit)
        if "error" in result:
            print(result["error"], file=sys.stderr)
            return 1
        for r in result["rows"]:
            dt = datetime.datetime.fromtimestamp(r["created_at"] / 1000.0, tz=datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            print(f"{dt} ({r['word_count']} words)\n{r['text']}\n")
        return 0

    if args.command == "words":
        if args.words_cmd == "list":
            result = list_custom_words()
            if "error" in result:
                print(result["error"], file=sys.stderr)
                return 1
            for w in result["words"]:
                if w.get("heard"):
                    print(f"{w['word']} (heard as: {', '.join(w['heard'])})")
                else:
                    print(w["word"])
            return 0
        if args.words_cmd == "add":
            if len(args.terms) == 1 and args.heard:
                entries = [{"word": args.terms[0], "heard": args.heard}]
            else:
                entries = list(args.terms)
            result = add_custom_words(entries)
            if "error" in result:
                print(result["error"], file=sys.stderr)
                return 1
            print(f"Added: {len(result['added'])}, Updated: {len(result['updated'])}, Skipped: {len(result['skipped'])}, Total: {result['total']}")
            return 0

    if args.command == "transcribe":
        res = transcribe_via_node(args.path, timestamps=args.timestamps)
        out = res["content"][0]["text"]
        if res.get("isError"):
            print(out, file=sys.stderr)
            return 1
        print(out)
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
