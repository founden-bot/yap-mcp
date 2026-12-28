# yap-mcp: Lokaler Offline-Spracherkennungs-MCP-Server & CLI (DSGVO-konform, kein API-Key)

**Sprachen:** [English](README.md) · **Deutsch (DACH / DSGVO)** · [Português (Brasil & Portugal)](README.pt-BR.md)

Lokaler Model Context Protocol (MCP) Server und CLI (`yap-transcribe`) fuer Claude Code, Claude Desktop, Cursor, VS Code, Windsurf und Gemini CLI. Transkribiert lokale Audiodateien direkt auf Ihrem Mac oder Windows-PC (NVIDIA Parakeet TDT v3 / Whisper), durchsucht lokale Yap-Diktate (`history.sqlite`, nur lesend) und synchronisiert Projektbegriffe in Yaps lokales Woerterbuch (`custom-words.json`). Kein Cloud-Upload, kein OpenAI/Deepgram-API-Schluessel.

## Schnellstart

```bash
git clone https://github.com/founden-bot/yap-mcp.git
cd yap-mcp && npm install
npx yap-transcribe ./aufnahme.wav
```

Oder ueber das offizielle MCP Registry (`cc.yapapp/yap`) sowie das universelle VSIX-Paket (`yap-mcp-1.1.0.vsix`) in den [GitHub Releases](https://github.com/founden-bot/yap-mcp/releases/latest) fuer VS Code, Cursor und Windsurf.

## Komplettes Offline-Diktat fuer Entwickler & DSGVO-Teams

- **Browser-Transkribierer ohne Upload (60 Min./Datei frei):** [yapapp.cc/de/audio-to-text](https://yapapp.cc/de/audio-to-text?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp-de)
- **DSGVO- & Flugmodus-Nachweis:** [yapapp.cc/de/offline-transcription](https://yapapp.cc/de/offline-transcription?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp-de)
- **Voice Coding fuer Mac & Windows:** [yapapp.cc/de/voice-coding](https://yapapp.cc/de/voice-coding?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp-de)
- **Direkter Kauf (Einzelplatz Lifetime 99 € bis 7. Jan. 2027 / Team-Pakete ab 267 €):** [yapapp.cc/de/teams#order](https://yapapp.cc/de/teams?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp-de#order)
