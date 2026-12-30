# yap-mcp

Private, on-device MCP server and Python CLI for [Yap](https://yapapp.cc/voice-coding) offline dictation.

Connect Claude Code, Cursor, Windsurf, Cline, Goose, or any MCP client to your local Yap dictation history (`history.sqlite`), sync codebase identifiers and domain names into Yap's local Custom Words (`custom-words.json`), and transcribe local audio files without uploading audio or needing an API key.

## Quick Start (`uvx` / `pip`)

Zero third-party Python dependencies. Requires Python 3.10+.

### Run as a stdio MCP server

```bash
uvx yap-mcp
```

Or install globally:

```bash
pip install yap-mcp
yap-mcp
```

### MCP client configuration (Claude Desktop, Cursor, Cline, Windsurf, Goose)

```json
{
  "mcpServers": {
    "yap": {
      "command": "uvx",
      "args": ["yap-mcp"]
    }
  }
}
```

### CLI commands

```bash
# Search local Yap dictations from the last 7 days
yap-mcp history --query "quarterly budget" --days 7

# List custom Words saved locally in Yap
yap-mcp words list

# Teach Yap codebase identifiers, names, or acronyms (atomic 0600 local write)
yap-mcp words add SupabaseClient --heard "super base client"
yap-mcp words add Parakeet Kowalczyk DSGVO

# Transcribe a local audio or video file on-device (delegates to @yapapp-cc/yap-mcp when Node.js is installed)
yap-mcp transcribe ~/Downloads/interview.m4a --timestamps
```

## MCP Tools

| Tool | Description |
| --- | --- |
| `search_dictations` | Searches local Yap desktop dictation history (`history.sqlite`, opened read-only) on macOS or Windows. |
| `list_custom_words` | Lists custom vocabulary terms (Words) saved locally in Yap (`custom-words.json`, read-only). |
| `add_custom_words` | Atomically adds or updates names, codebase symbols, and domain acronyms in Yap's local `custom-words.json` (`0600` permissions, preserving unknown fields and all declined entries; aborts safely on malformed JSON). |
| `transcribe_audio` | Transcribes local audio/video files on-device via `@yapapp-cc/yap-mcp` (NVIDIA Parakeet TDT 0.6B v3 across 25 European languages; zero audio upload, zero API key). |

## Environment Variables

- `YAP_HISTORY_FILE`: Optional explicit path to Yap's `history.sqlite` (auto-detected on macOS Direct, Setapp, Mac App Store, and Windows `%APPDATA%\Yap`).
- `YAP_WORDS_FILE`: Optional explicit path to Yap's `custom-words.json` (auto-detected by most recently updated edition).

## Live Hold-to-Talk Offline Dictation (Mac, Windows, iPhone, Android)

`yap-mcp` connects AI coding assistants and scripts to your local Yap files and on-device transcription. For live hold-to-talk voice dictation straight into any app or terminal (0.56s median latency on Apple Silicon, zero cloud uploads):

- **Download Yap (3 free days, no card):** https://yapapp.cc/voice-coding
- **Free browser-local file transcriber:** https://yapapp.cc/audio-to-text
- **Own Yap Pro once ($99 launch Lifetime or $49 first year, no cloud subscription required):** https://yapapp.cc/pricing
- **Multi-seat Engineering & Privacy Team Lifetime packs:** https://yapapp.cc/teams/lifetime

## License

MIT. Made by [Yap](https://yapapp.cc) (O-mega Enterprise Inc.). Questions: hello@yapapp.cc
