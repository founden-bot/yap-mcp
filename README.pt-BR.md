# yap-mcp: Servidor MCP e CLI de Transcrição de Audio Offline (LGPD, sem chave de API)

**Idiomas:** [English](README.md) · [Deutsch (DACH / DSGVO)](README.de.md) · **Português (Brasil & Portugal / LGPD)**

Servidor Model Context Protocol (MCP) local e CLI (`yap-transcribe`) para Claude Code, Claude Desktop, Cursor, VS Code, Windsurf e Gemini CLI. Transcreve arquivos de áudio localmente no seu Mac ou Windows (NVIDIA Parakeet TDT v3 / Whisper), busca ditados locais do Yap (`history.sqlite`, somente leitura) e sincroniza termos do repositório para o vocabulário local (`custom-words.json`). Zero envio para a nuvem, sem chave de API.

## Início rapido

```bash
git clone https://github.com/founden-bot/yap-mcp.git
cd yap-mcp && npm install
npx yap-transcribe ./gravacao.wav
```

Também disponivel no Registro Oficial MCP (`cc.yapapp/yap`) e como extensão universal VSIX (`yap-mcp-1.1.0.vsix`) em [GitHub Releases](https://github.com/founden-bot/yap-mcp/releases/latest) para VS Code, Cursor e Windsurf.

## Ditado Offline Completo para Desenvolvedores e Equipes (BRL / EUR)

- **Transcritor local no navegador (60 min/arquivo grátis):** [yapapp.cc/pt/audio-to-text](https://yapapp.cc/pt/audio-to-text?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp-pt)
- **Central LGPD e Prova Modo Avião:** [yapapp.cc/pt/offline-transcription](https://yapapp.cc/pt/offline-transcription?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp-pt)
- **Programação por voz (Voice Coding):** [yapapp.cc/pt/voice-coding](https://yapapp.cc/pt/voice-coding?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp-pt)
- **Compra direta Stripe (Vitalício individual R$ 549 até 7 jan 2027 / Equipes a partir de R$ 1.446):** [yapapp.cc/pt/teams#order](https://yapapp.cc/pt/teams?utm_source=github&utm_medium=readme&utm_campaign=yap-mcp-pt#order)
