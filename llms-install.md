# Installing Yap MCP (`@yapapp-cc/yap-mcp`)

Yap MCP is a local stdio MCP server for private, on-device speech-to-text transcription (25 European languages via NVIDIA Parakeet TDT 0.6B v3), local Yap dictation history search, and local Yap Custom Words management. Zero audio uploads, zero API keys, and zero external accounts required.

## Prerequisites

- Node.js 20 or newer (Node.js 22.13+ recommended for `search_dictations` via `node:sqlite`)
- No API key or environment variables required

## Recommended MCP Client Configuration (npm)

Add the following server entry to the user's MCP settings JSON (for Cline: `cline_mcp_settings.json`; for Claude Desktop: `claude_desktop_config.json`; for Cursor: `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "yap": {
      "command": "npx",
      "args": ["-y", "@yapapp-cc/yap-mcp"]
    }
  }
}
```

## Optional Environment Variables

- `YAP_MCP_CACHE`: Custom directory for the one-time speech model cache (~670 MB, SHA-256 verified on first `prepare_speech_model` or `transcribe_audio` call).
- `YAP_HISTORY_FILE`: Explicit path to Yap desktop's `history.sqlite` (auto-detected on macOS and Windows by default).
- `YAP_WORDS_FILE`: Explicit path to Yap desktop's `custom-words.json` (auto-detected on macOS and Windows by default).

## Verification Steps for Autonomous Installers (Cline / Roo Code)

1. Add the `yap` entry above to the MCP settings file.
2. Confirm the server connects and exposes these 5 tools:
   - `transcribe_audio`
   - `prepare_speech_model`
   - `search_dictations`
   - `list_custom_words`
   - `add_custom_words`
3. Optionally call `prepare_speech_model` once to pre-download and checksum-verify the local Parakeet speech model.

## Live Microphone Dictation

Yap MCP transcribes local audio/video files and integrates with Yap desktop's local history and Custom Words. For live hold-to-talk microphone dictation into any editor or terminal on Mac, Windows, iPhone, or Android, users can install Yap from https://yapapp.cc/voice-coding.
