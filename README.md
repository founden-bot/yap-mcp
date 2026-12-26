# Yap MCP: private, on-device speech to text for AI assistants

Give Claude, Cursor, VS Code, Windsurf or any MCP client the ability to **transcribe audio files on your own computer**, and to **search what you dictated with the Yap app**. No upload, no API key, no account.

Yap MCP uses NVIDIA Parakeet TDT v3 through sherpa-onnx, on your CPU. The server downloads the speech model once (about 670 MB) and verifies its checksum. It processes audio locally. Your assistant receives the text it requests.

**Want to dictate a live prompt?** The server takes files. The [Mac app](https://yapapp.cc/mac?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=live) takes microphone input and types into your editor or terminal. [Try a prompt in Claude Code or Cursor](#dictate-a-prompt-on-mac).

## Tools

| Tool | What it does |
| --- | --- |
| `transcribe_audio` | Transcribes a local audio or video file of any length: WAV, MP3, M4A/AAC, MP4, FLAC, OGG, Opus, WebM, AIFF, CAF and more. Detects the language automatically among 25 European languages. Optional start-time stamps per passage and Yap's cleanup (capitalization, punctuation, "um" removed). |
| `search_dictations` | Searches the dictation history the Yap app keeps on this computer (Mac and Windows), newest first. Read-only. |
| `prepare_speech_model` | Downloads and verifies the speech model ahead of the first transcription, or reports its status. |

Ask your assistant things like "transcribe ~/Downloads/interview.m4a with timestamps", "summarize the voice memo on my desktop", or "what did I dictate about the budget this week?".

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

**Claude Code**:

```sh
claude mcp add yap -- npx -y github:founden-bot/yap-mcp
```

**Claude Code plugin**: `/plugin marketplace add founden-bot/yap-mcp`, then `/plugin install yap@yap`. The plugin runs the server from its own folder (`node ${CLAUDE_PLUGIN_ROOT}/src/index.js`) with the dependencies pinned in `package-lock.json`, and adds the `transcribe-recordings` skill.

**Gemini CLI**: `gemini extensions install https://github.com/founden-bot/yap-mcp`.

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

## Voice-to-Prompt Workflows, Benchmarks & Team Lifetime Bundles

- **Open-source Voice Coding Kit (Claude Code, Cursor, Obsidian, Raycast scripts & Words packs):** https://github.com/founden-bot/offline-voice-coding-kit
- **16 silent voice-to-prompt blueprints (CC BY 4.0):** [yapapp.cc/workflows](https://yapapp.cc/workflows?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=workflows)
- **Measured Apple Silicon latency & 25-language FLEURS benchmark:** 0.56s median latency on Apple M5 Pro (1.44s on M2 Pro); 10.1% median WER at 20x real-time across 25 languages ([CERN Zenodo DOI 10.5281/zenodo.25139494](https://yapapp.cc/data/on-device-asr-benchmark)).
- **One-time pricing & Engineering Team Lifetime Bundles:** Individual Lifetime Pro ($99 launch / $129 regular) at [yapapp.cc/pricing#prepaid](https://yapapp.cc/pricing?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=lifetime#prepaid), or self-serve **Multi-Seat Team Lifetime Bundles** ($267 for 3 seats, $395 for 5 seats, $690 for 10 seats once, instant Stripe VAT/EIN invoice, zero renewals) at [yapapp.cc/teams/lifetime](https://yapapp.cc/teams/lifetime?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=teams).
- **InfoSec & IT procurement one-pager (zero cloud audio, firewall allowlist, 3-year TCO calculator):** [yapapp.cc/procurement/engineering](https://yapapp.cc/procurement/engineering?utm_source=github&utm_medium=readme&utm_campaign=mac-mcp&utm_content=procurement)

## License

MIT for this code. The speech model is NVIDIA Parakeet TDT 0.6B v3 (CC-BY-4.0), ONNX conversion by the sherpa-onnx project (Apache-2.0).

Made by [Yap](https://yapapp.cc), O-mega Enterprise Inc. Questions: hello@yapapp.cc
