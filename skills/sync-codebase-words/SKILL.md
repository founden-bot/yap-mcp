---
name: sync-codebase-words
description: Extract project-specific identifiers, brand names, packages, and domain acronyms from the current repository and save them into Yap's local custom vocabulary (Words) using list_custom_words and add_custom_words. Use when the user wants Yap dictation to spell codebase terms, client names, or technical jargon accurately offline.
---

# Sync codebase vocabulary to Yap Words

Yap's local custom vocabulary (`custom-words.json`) runs strictly on the user's computer (Mac and Windows) so spoken codebase symbols, library names, acronyms, and proper nouns are spelled right in Claude Code, Cursor, terminals, and every other app.

## Steps

1. Call `list_custom_words` first to see what terms the user already has in Yap.
2. Inspect the repository's top-level manifests and docs (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `README.md`, or key schema/model files) to gather 10 to 30 high-value terms that speech recognition commonly mishears:
   - Product, company, and client proper nouns
   - Uncommon library/framework names (for example `sherpa-onnx`, `SupabaseClient`, `NextRequest`, `Parakeet`)
   - Domain acronyms and multi-word technical phrases
3. Skip ordinary English words that standard speech models already spell reliably.
4. Show the candidate list concisely (or add directly if the user explicitly asked to sync them now), then call `add_custom_words` with `{ words: [{ word, heard }] }`.
5. Confirm which words were added locally and note that Yap picks them up on the user's computer with zero cloud upload.
