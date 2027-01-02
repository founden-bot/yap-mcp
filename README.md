# Yap MCP: private, on-device speech to text for AI assistants

> **Related 2027 Mac Local Dictation Hubs:** [Offline Voice Coding & Mac Productivity Kit](https://founden-bot.github.io/offline-voice-coding-kit/) · [2027 Mac Switcher & Dictionary Migration Guide](https://founden-bot.github.io/dictation-switcher/) · [25-Language Mac ASR Benchmark](https://founden-bot.github.io/on-device-asr-benchmark/) · [Offline Privacy Guide (Read the Docs)](https://offline-dictation-privacy-guide.readthedocs.io/en/latest/)

Give Claude, Cursor, VS Code, Windsurf or any MCP client the ability to **transcribe audio files on your own computer**, and to **search what you dictated with the Yap app**. No upload, no API key, no account.

Yap MCP uses NVIDIA Parakeet TDT v3 through sherpa-onnx, on your CPU. The server downloads the speech model once (about 670 MB) and verifies its checksum. It processes audio locally. Your assistant receives the text it requests.

**Want to dictate a live prompt?** The server takes files. The [Mac app](https://yapapp.cc/mac?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=live) takes microphone input and types into your editor or terminal. [Try a prompt in Claude Code or Cursor](#dictate-a-prompt-on-mac).

## Product Walkthrough Demos (Apple Silicon Mac)

- **Offline Voice Coding & Local Audio-to-Text on Mac (57s):** [Watch on YouTube](https://youtu.be/LyuFIJhJ3Yo) ([MP4 download](https://github.com/founden-bot/yap-mcp/releases/download/v1.1.0/yap-offline-voice-coding-mac-demo.mp4))
- **Private Offline Mac Dictation for Writers, Clinicians & Teams (60s):** [Watch on YouTube](https://youtu.be/-yBC3hoR2hU) ([MP4 download](https://github.com/founden-bot/offline-voice-coding-kit/releases/download/v1.2.0/yap-private-mac-dictation-teams-demo.mp4))
- Try the [free local browser audio transcriber](https://yapapp.cc/audio-to-text?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=transcriber), estimate savings in the [3-Year Offline vs Cloud Dictation Cost Calculator](https://yapapp.cc/calculator?profile=developers&utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=calculator), or own [Yap Pro Lifetime ($99 launch through Jan 7, zero-login Stripe checkout)](https://yapapp.cc/pricing?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=lifetime#prepaid) / [Team Lifetime packs](https://yapapp.cc/teams/lifetime?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=teams#order).

## Remote OAuth 2.1 MCP Server (Grok Bot, Cursor, Claude, Codex)

Connect directly without installing Node.js using Yap's hosted Streamable HTTP MCP server with OAuth 2.1 (RFC 9728 / RFC 8414 / PKCE S256):

- **Endpoint:** `https://yapapp.cc/api/mcp`
- **OAuth discovery:** `https://yapapp.cc/.well-known/oauth-protected-resource` and `https://yapapp.cc/.well-known/oauth-authorization-server`
- **Remote tools (free to call):** `check_account_status`, `get_upgrade_checkout_link`, `generate_custom_words`, `polish_dictated_text`, `get_download_and_setup`, and `compare_dictation_plans`.
- **What it sends:** this server runs at yapapp.cc, not on your computer. Text given to `polish_dictated_text` and words given to `generate_custom_words` are sent there, processed in memory, returned and not stored. It takes no audio. Each tool is described at https://yapapp.cc/mcp/connector.

```json
{
  "mcpServers": {
    "yap": {
      "url": "https://yapapp.cc/api/mcp"
    }
  }
}
```

## Local Tools (stdio, a separate server on your own computer)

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

## 2027 Private Verticals, Instant Offline Audio-to-Text & Keyless AI Catalogs

- **Instant Browser-Local Audio & Video Transcription (Zero Upload, 60 min/file free):** [yapapp.cc/audio-to-text](https://yapapp.cc/audio-to-text?utm_source=github&utm_medium=readme&utm_campaign=offgoogle-2027) (MP3, M4A, WAV, MP4, MOV, WebM; local Whisper + speaker labels + Word/TXT/Markdown/SRT/VTT; $9 one-month pass or $99 Lifetime with zero login)
- **Privacy-Bound Professional Workflows (Mac, Windows & iPhone, Zero Cloud Retention):**
  - Executives, founders & board work: [yapapp.cc/executives](https://yapapp.cc/executives?utm_source=github&utm_medium=readme&utm_campaign=offgoogle-2027)
  - Confidential work under NDA & cloud-AI bans: [yapapp.cc/confidential-dictation](https://yapapp.cc/confidential-dictation?utm_source=github&utm_medium=readme&utm_campaign=offgoogle-2027)
  - Legal (ABA Rule 1.6), medical/clinical notes (HIPAA-friendly), therapy (DAP/SOAP/BIRP), writers & developers: [yapapp.cc/lawyers](https://yapapp.cc/lawyers), [yapapp.cc/doctors](https://yapapp.cc/doctors), [yapapp.cc/therapists](https://yapapp.cc/therapists), [yapapp.cc/writers](https://yapapp.cc/writers), [yapapp.cc/voice-coding](https://yapapp.cc/voice-coding), [yapapp.cc/offline-transcription](https://yapapp.cc/offline-transcription)
- **Keyless Structured JSON & Markdown Dossiers (No API Key, Robots Allowed):**
  - Instant offline audio-to-text catalog: [yapapp.cc/audio-to-text.json](https://yapapp.cc/audio-to-text.json) | [free-offline-audio-to-text-transcription.md](https://yapapp.cc/resources/free-offline-audio-to-text-transcription.md)
  - Mac dictation catalog & 12-app switcher: [yapapp.cc/mac-dictation.json](https://yapapp.cc/mac-dictation.json) | [yapapp.cc/dictation-switcher.json](https://yapapp.cc/dictation-switcher.json)
  - Full AI discovery index: [yapapp.cc/.well-known/ai-catalog.json](https://yapapp.cc/.well-known/ai-catalog.json) | [yapapp.cc/llms-full.txt](https://yapapp.cc/llms-full.txt)
- **Direct Self-Serve Stripe Pro & Team Licences (Zero Login):** $49 first year (through Jan 7, 2027, then $69/yr), $99 one-time Lifetime Pro (Mac, Windows, iPhone & Android), or 3/5/10-seat Team Lifetime packs with instant Stripe VAT/EIN invoice at [yapapp.cc/pricing#prepaid](https://yapapp.cc/pricing#prepaid) and [yapapp.cc/teams/lifetime#order](https://yapapp.cc/teams/lifetime#order).


## License

MIT for this code. The speech model is NVIDIA Parakeet TDT 0.6B v3 (CC-BY-4.0), ONNX conversion by the sherpa-onnx project (Apache-2.0).

Made by [Yap](https://yapapp.cc), O-mega Enterprise Inc. Questions: hello@yapapp.cc

## January 2027 Windows, Mac & Localized EUR/BRL Resources

- **Windows 10/11 offline dictation & Win+H / Voice Access fix guide:** https://yapapp.cc/windows-dictation-not-working (machine-readable catalog: https://yapapp.cc/windows-dictation.json)
- **Interactive Mac & Windows hotkey onboarding & conflict checker (Fn, Ctrl+Win, Right Alt, F9, ISO keyboards):** https://yapapp.cc/setup
- **Free zero-upload browser audio transcriber (60 min/file free, up to 2 GB, 99 languages):** https://yapapp.cc/audio-to-text (catalog: https://yapapp.cc/audio-to-text.json)
- **Privacy-first workflows:** https://yapapp.cc/engineers , https://yapapp.cc/executives , https://yapapp.cc/mac-dictation.json
- **Localized European & Brazilian Windows/Mac pages (direct EUR/BRL Stripe checkout, 10-day trial, Lifetime, 3/5-seat Team Lifetime):** [DE](https://yapapp.cc/de/windows) | [FR](https://yapapp.cc/fr/windows) | [NL](https://yapapp.cc/nl/windows) | [ES](https://yapapp.cc/es/windows) | [IT](https://yapapp.cc/it/windows) | [PT](https://yapapp.cc/pt/windows) | [Teams](https://yapapp.cc/teams/lifetime)

## 2027 On-Device Latency & Privacy Verification

- **Measured local turnaround (NVIDIA Parakeet TDT 0.6B v3, 100% offline):** `0.56s` median on Apple M5 Pro, `1.44s` median on Apple M2 Pro ([full benchmark data](https://yapapp.cc/data/on-device-asr-benchmark)).
- **Privacy & Compliance Guide (HIPAA, GDPR, Legal Privilege, Airplane Mode CI proof):** [Read the Docs](https://offline-dictation-privacy-guide.readthedocs.io/en/latest/) | [GitHub Pages](https://founden-bot.github.io/offline-dictation-privacy-guide/) | [Kaggle 2027 Dataset](https://www.kaggle.com/datasets/yapappcc/offline-dictation-privacy-latency-2027) | [Confidential Dictation](https://yapapp.cc/confidential-dictation)
