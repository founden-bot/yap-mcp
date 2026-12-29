# Yap MCP: private, on-device speech to text for AI assistants

**Languages:** [English](README.md) · [Deutsch (DACH / DSGVO)](README.de.md) · [Português (Brasil & Portugal / LGPD)](README.pt-BR.md)


Give Claude, Cursor, VS Code, Windsurf or any MCP client the ability to **transcribe audio files on your own computer**, and to **search what you dictated with the Yap app**. No upload, no API key, no account.

Yap MCP uses NVIDIA Parakeet TDT v3 through sherpa-onnx, on your CPU. The server downloads the speech model once (about 670 MB) and verifies its checksum. It processes audio locally. Your assistant receives the text it requests.

**Verify your exact privacy & offline workflow before installing:** Check OS support, outbound firewall allowlists, SHA-256 verification commands, and a browser connectivity check at [yapapp.cc/verify?role=developer](https://yapapp.cc/verify?role=developer&utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=verify).

**Want to dictate a live prompt?** The server takes files. The [Mac app](https://yapapp.cc/mac?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=live) takes microphone input and types into your editor or terminal. [Try a prompt in Claude Code or Cursor](#dictate-a-prompt-on-mac).


**Which part works offline?** [Read the network isolation test for the signed Mac recognizer](https://github.com/founden-bot/yap-checks/blob/02e258ebdf72db2328ce578bc82cfef6e6321951/engine.mjs). The [Mac app](https://yapapp.cc/mac?utm_source=github&utm_medium=readme&utm_campaign=mac_offline_test&utm_content=yap-mcp) can type into an editor with the network disconnected after setup. MCP passes requested text to your assistant, which may need a connection. To test local speech before installing, [load the English browser model](https://yapapp.cc/offline-test?utm_source=github&utm_medium=readme&utm_campaign=mac_offline_test&utm_content=mcp-clip), disconnect and choose a short clip. This checks the browser model only.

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
    "yap": { "command": "npx", "args": ["-y", "github:founden-bot/yap-mcp"] }
  }
}
```

**VS Code, Cursor, and Windsurf (one-click VSIX)**: download [yap-mcp-1.1.0.vsix](https://github.com/founden-bot/yap-mcp/releases/download/v1.1.0/yap-mcp-1.1.0.vsix) and run `Extensions: Install from VSIX...`, or search **Yap** (`cc.yapapp/yap`) in the Official MCP Registry / GitHub MCP Registry (`@mcp`).

**Claude Code**:

```sh
claude mcp add yap -- npx -y github:founden-bot/yap-mcp
```

**Claude Code plugin**: `/plugin marketplace add founden-bot/yap-mcp`, then `/plugin install yap@yap`. The plugin runs the server from its own folder (`node ${CLAUDE_PLUGIN_ROOT}/src/index.js`) with the dependencies pinned in `package-lock.json`, and adds the `transcribe-recordings` and `sync-codebase-words` skills.

**Gemini CLI (v1.2.0, official gallery)**: `gemini extensions install https://github.com/founden-bot/yap-mcp` - ships `GEMINI.md` context plus `/yap:transcribe`, `/yap:dictations`, and `/yap:words` slash commands (zero API key, 100% local).

**Cursor, Windsurf, VS Code, Cline, Zed and other clients**: add a stdio server with command `npx` and arguments `-y github:founden-bot/yap-mcp`.

The first transcription reports progress while the model downloads. Once the model is ready, transcription runs offline. The client you use may still need an internet connection.

## In the terminal

The same engine as a command: `npx -y -p github:founden-bot/yap-mcp yap-transcribe memo.m4a` prints the transcript (add `--timestamps` for start times, several files at once are fine).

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

- **Try local transcription in your browser (zero install):** [yapapp.cc/audio-to-text](https://yapapp.cc/audio-to-text?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=demo)
- **Developer 3-Year Cost Calculator & Voice-Coding Playbook:** [3-Year Savings Calculator](https://yapapp.cc/calculator?profile=developers&utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=calculator) · [Claude Code & Cursor Local Playbook](https://yapapp.cc/playbooks/claude-code-cursor-local-voice-coding?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=playbook)
- **Zero-Login Stripe Checkout:** [Own Yap Pro Lifetime ($99 launch through Jan 7, regular $129 once)](https://yapapp.cc/pricing?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=lifetime#prepaid) or [5-Seat Team Lifetime Pack ($395 once with VAT/EIN invoice)](https://yapapp.cc/teams/lifetime?seats=5&utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=teams#order).

## Real Product Walkthrough Demos (Recorded on Apple Silicon Mac)

- **[Watch Demo 1 (57s MP4): Offline Voice Coding, Live Local Browser Transcription & 3-Year Savings Calculator](https://github.com/founden-bot/offline-voice-coding-kit/releases/download/v1.2.0/yap-offline-voice-coding-mac-demo.mp4) ([Watch on YouTube](https://youtu.be/LyuFIJhJ3Yo))**
- **[Watch Demo 2 (60s MP4): Private Offline Dictation for Writers, Clinicians, HIPAA/GDPR Teams & Zero-Login Stripe Checkout](https://youtu.be/-yBC3hoR2hU) ([MP4 download](https://github.com/founden-bot/offline-voice-coding-kit/releases/download/v1.2.0/yap-private-mac-dictation-teams-demo.mp4))**

## License

MIT for this code. The speech model is NVIDIA Parakeet TDT 0.6B v3 (CC-BY-4.0), ONNX conversion by the sherpa-onnx project (Apache-2.0).

Made by [Yap](https://yapapp.cc), O-mega Enterprise Inc. Questions: hello@yapapp.cc

- **Self-hosted Nextcloud & LibreOffice Writer:** [Yap for Nextcloud (AGPL-3.0, browser-local Whisper, zero GPU server)](https://yapapp.cc/nextcloud?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp&utm_content=nextcloud) ([Deutsch](https://yapapp.cc/de/nextcloud)) and [Yap for LibreOffice Writer (.oxt, MIT)](https://yapapp.cc/libreoffice?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp&utm_content=libreoffice) ([Deutsch](https://yapapp.cc/de/libreoffice)).
