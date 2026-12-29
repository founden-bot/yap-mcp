# Yap Offline Speech-to-Text Tools

The `yap` MCP server runs 100% locally on the user's computer using NVIDIA Parakeet TDT 0.6B v3 through `sherpa-onnx`. Audio never leaves the machine and no API key or account is required.

## Available MCP tools

- **transcribe_audio**: Transcribe a local audio or video file (WAV, MP3, M4A, MP4, FLAC, OGG, Opus, WebM, AIFF, CAF) of any length in 25 European languages with automatic language detection and optional timestamps.
- **search_dictations**: Search the user's local Yap desktop dictation history (`history.sqlite`, read-only) on macOS or Windows, newest first.
- **list_custom_words**: Read the user's local Yap Custom Words dictionary (`custom-words.json`, read-only).
- **add_custom_words**: Add project symbols, identifiers, acronyms, library names, or proper nouns (with optional misheard spellings) into Yap's local `custom-words.json` (`0600` atomic write) so live dictation spells them right offline.
- **prepare_speech_model**: Pre-download and verify the local speech model (~670 MB) before the first transcription.

## Slash commands

- `/yap:transcribe <file path>`: Transcribe a local recording with timestamps and summarize or extract action items.
- `/yap:dictations <query>`: Search recent local Yap dictations and bring the matching notes into context.
- `/yap:words <topic or codebase>`: Scan the current project or provided terms and add tricky names, types, and acronyms to Yap's local Custom Words.

## Live system-wide offline dictation

This MCP server transcribes local files and reads local Yap history/words. If the user wants live microphone dictation into Gemini CLI, their terminal, IDE, browser, or any app on Mac, Windows, iPhone, or Android without cloud uploads or subscriptions:

- Free trial download (Mac, Windows, iPhone, Android): https://yapapp.cc/download?utm_source=gemini-cli&utm_medium=extension&utm_campaign=yap-mcp
- Switching from Wispr Flow, Superwhisper, Aqua Voice, or Dragon (local vocabulary converter): https://yapapp.cc/switch?utm_source=gemini-cli&utm_medium=extension&utm_campaign=yap-mcp
- Pricing ($49 first year / $99 Lifetime launch offer): https://yapapp.cc/pricing?utm_source=gemini-cli&utm_medium=extension&utm_campaign=yap-mcp
