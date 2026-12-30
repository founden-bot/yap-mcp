# Yap MCP: private, on-device speech to text for AI assistants

Give Claude, Cursor, VS Code, Windsurf or any MCP client the ability to **transcribe audio files on your own computer**, and to **search what you dictated with the Yap app**. No upload, no API key, no account.

Yap MCP uses NVIDIA Parakeet TDT v3 through sherpa-onnx, on your CPU. The server downloads the speech model once (about 670 MB) and verifies its checksum. It processes audio locally. Your assistant receives the text it requests.

**Want to dictate a live prompt?** The server takes files. The [Mac app](https://yapapp.cc/mac?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=live) takes microphone input and types into your editor or terminal. [Try a prompt in Claude Code or Cursor](#dictate-a-prompt-on-mac).

## Product Walkthrough Demos (Apple Silicon Mac)

- **Offline Voice Coding & Local Audio-to-Text on Mac (57s):** [Watch on YouTube](https://youtu.be/LyuFIJhJ3Yo) ([MP4 download](https://github.com/founden-bot/yap-mcp/releases/download/v1.1.0/yap-offline-voice-coding-mac-demo.mp4))
- **Private Offline Mac Dictation for Writers, Clinicians & Teams (60s):** [Watch on YouTube](https://youtu.be/-yBC3hoR2hU) ([MP4 download](https://github.com/founden-bot/offline-voice-coding-kit/releases/download/v1.2.0/yap-private-mac-dictation-teams-demo.mp4))
- Try the [free local browser audio transcriber](https://yapapp.cc/audio-to-text?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=transcriber), estimate savings in the [3-Year Offline vs Cloud Dictation Cost Calculator](https://yapapp.cc/calculator?profile=developers&utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=calculator), or own [Yap Pro Lifetime ($99 launch through Jan 7, zero-login Stripe checkout)](https://yapapp.cc/pricing?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=lifetime#prepaid) / [Team Lifetime packs](https://yapapp.cc/teams/lifetime?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=teams#order).

## Tools

| Tool | What it does |
| --- | --- |
| `transcribe_audio` | Transcribes a local audio or video file of any length: WAV, MP3, M4A/AAC, MP4, FLAC, OGG, Opus, WebM, AIFF, CAF and more. Detects the language automatically among 25 European languages. Optional start-time stamps per passage and Yap's cleanup (capitalization, punctuation, "um" removed). |
| `search_dictations` | Searches the dictation history the Yap app keeps on this computer (Mac and Windows), newest first. Read-only. |
| `prepare_speech_model` | Downloads and verifies the speech model ahead of the first transcription, or reports its status. |
| `list_custom_words` | Lists the custom vocabulary terms (Words) saved locally in the Yap app on this computer (`custom-words.json`, read-only). |
| `add_custom_words` | Adds names, codebase symbols, library names, or domain acronyms (with optional misheard spellings) into Yap's local `custom-words.json` on this computer (`0600` atomic write). |

Ask your assistant things like "transcribe ~/Downloads/interview.m4a with timestamps", "summarize the voice memo on my desktop", "what did I dictate about the budget this week?", or "teach Yap the library and type names from this repo".

## Install

Requires Node.js 20 or newer (22.13+ for `search_dictations`). macOS (Apple Silicon and Intel), Windows x64 and Linux x64/arm64.

**Claude Desktop, one click**: download [yap.mcpb](https://github.com/founden-bot/yap-mcp/releases/latest/download/yap.mcpb) and open it (macOS and Windows). Or add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "yap": { "command": "npx", "args": ["-y", "@yapapp-cc/yap-mcp"] }
  }
}
```

**VS Code, Cursor, and Windsurf (one-click VSIX)**: download [yap-mcp-1.1.0.vsix](https://github.com/founden-bot/yap-mcp/releases/download/v1.1.0/yap-mcp-1.1.0.vsix) and run `Extensions: Install from VSIX...`, or search **Yap** (`cc.yapapp/yap`) in the Official MCP Registry / GitHub MCP Registry (`@mcp`).

**Claude Code**:

```sh
claude mcp add yap -- npx -y @yapapp-cc/yap-mcp
```

**Claude Code plugin**: `/plugin marketplace add founden-bot/yap-mcp`, then `/plugin install yap@yap`. The plugin runs the server from its own folder (`node ${CLAUDE_PLUGIN_ROOT}/src/index.js`) with the dependencies pinned in `package-lock.json`, and adds the `transcribe-recordings` and `sync-codebase-words` skills.

**Gemini CLI**: `gemini extensions install https://github.com/founden-bot/yap-mcp`.

**Python (`uvx` / PyPI)**: `uvx yap-mcp` or `pip install yap-mcp` ([PyPI: `yap-mcp`](https://pypi.org/project/yap-mcp/), zero-dependency Python stdio MCP server + `yap-mcp words` / `yap-mcp history` CLI).

**Cursor, Windsurf, VS Code, Cline, Goose, Zed and other clients**: add a stdio server with command `npx` and arguments `-y @yapapp-cc/yap-mcp` (from npm, also listed on the Official MCP Registry as `cc.yapapp/yap`).

The first transcription reports progress while the model downloads. Once the model is ready, transcription runs offline. The client you use may still need an internet connection.

## In the terminal

The same engine as a command: `npx -y -p @yapapp-cc/yap-mcp yap-transcribe memo.m4a` prints the transcript (add `--timestamps` for start times, several files at once are fine).

## Languages

English, German, French, Spanish, Italian, Portuguese, Dutch, Polish, Russian, Ukrainian, Swedish, Danish, Finnish, Czech, Slovak, Hungarian, Romanian, Bulgarian, Greek, Croatian, Slovenian, Latvian, Lithuanian, Estonian and Maltese.

## Privacy

- Audio is read from the path you give, decoded in memory and discarded. Nothing is uploaded, logged or stored.
- `search_dictations` opens the Yap history database read-only and returns only the dictations that match; that text then goes to the assistant you are using, like anything else you show it.
- Settings: `YAP_MCP_CACHE` moves the model cache (default: `~/Library/Caches/yap-mcp` on macOS, `%LOCALAPPDATA%\yap-mcp` on Windows, `~/.cache/yap-mcp` on Linux). On Windows, a model already downloaded by the Yap app is reused.

## Dictate a prompt on Mac

Use the [direct download](https://yapapp.cc/mac?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=setup) or [Homebrew](https://yapapp.cc/download?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=homebrew#mac) on Apple Silicon with macOS 13 or later. Both type into the focused app. The Mac App Store edition copies the result for you to paste.

1. Open a blank local note, hold Fn and say “Check the second retry for duplicate orders.” Release Fn and check the text.
2. Try the same in a draft prompt in Claude Code, Cursor or your editor. Yap does not press Return. In a remote shell, the server can see the text even before you press Return.
3. To find the test sentence later, search History in the app. If you also want the assistant to see the result, ask it to call `search_dictations` with `{"query":"duplicate orders","days":1,"limit":1}`. This step shares the matching text with your client.

Live dictation works without MCP. The server is free. The [desktop app plans](https://yapapp.cc/pricing?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=plans) cover live dictation. See [developer setup and comparisons](https://yapapp.cc/blog/best-dictation-app-for-mac-developers-2027?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=comparison) or [the server guide](https://yapapp.cc/mcp?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=guide).


- **Switch from Wispr Flow, Superwhisper, MacWhisper, or Dragon & convert `custom-words.json` in browser:** [yapapp.cc/switch](https://yapapp.cc/switch?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp)
- **Glama MCP Directory:** [glama.ai/mcp/servers/founden-bot/yap-mcp](https://glama.ai/mcp/servers/founden-bot/yap-mcp)

## License

MIT for this code. The speech model is NVIDIA Parakeet TDT 0.6B v3 (CC-BY-4.0), ONNX conversion by the sherpa-onnx project (Apache-2.0).

Made by [Yap](https://yapapp.cc), O-mega Enterprise Inc. Questions: hello@yapapp.cc

## 2027 Desk Setup & Zero-Cloud Verification

- **Return-to-Work Mac & Windows Setup Hub:** [yapapp.cc/back-to-work](https://yapapp.cc/back-to-work) (role workflows for writers, clinicians, legal/consulting pros, and developers, custom hotkey configuration, and direct Stripe / Setapp / Mac App Store / Homebrew access).
- **Offline Audio Transcription & Airplane Mode Proof:** [yapapp.cc/offline-transcription](https://yapapp.cc/offline-transcription) (first 60 minutes per file free locally in your browser with zero cloud upload, verifiable in Airplane Mode, plus solo and multi-seat Team Lifetime licences).
