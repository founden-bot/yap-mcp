// Local custom vocabulary (Words) for the Yap desktop app (Mac and Windows).
// Reads and updates custom-words.json strictly on this computer using atomic 0600 writes
// that preserve existing entries and declined proposals. Zero network requests.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const MAX_WORD_LENGTH = 80;
const MAX_DECLINED = 2000;

export function yapDataDirs() {
  if (process.platform === 'darwin') {
    const support = path.join(os.homedir(), 'Library', 'Application Support', 'Yap');
    const mas = path.join(os.homedir(), 'Library', 'Containers', 'cc.yapapp.mac', 'Data', 'Library', 'Application Support', 'Yap');
    return [support, mas];
  }
  if (process.platform === 'win32') {
    return [path.join(process.env.APPDATA || path.join(os.homedir(), 'AppData', 'Roaming'), 'Yap')];
  }
  return [path.join(process.env.XDG_CONFIG_HOME || path.join(os.homedir(), '.config'), 'Yap')];
}

function dirMtime(dir) {
  for (const rel of ['custom-words.json', path.join('dictation-history', 'history.sqlite'), '.']) {
    try { return fs.statSync(path.join(dir, rel)).mtimeMs; } catch { continue; }
  }
  return 0;
}

export function resolveWordsFile() {
  if (process.env.YAP_WORDS_FILE) return process.env.YAP_WORDS_FILE;
  const existing = yapDataDirs().filter(dir => fs.existsSync(dir));
  if (!existing.length) return null;
  existing.sort((a, b) => dirMtime(b) - dirMtime(a));
  return path.join(existing[0], 'custom-words.json');
}

function readStore(file) {
  if (!fs.existsSync(file)) return { words: [], declined: [] };
  try {
    const raw = JSON.parse(fs.readFileSync(file, 'utf8'));
    const words = Array.isArray(raw.words)
      ? raw.words
          .filter(item => item && typeof item.word === 'string' && Array.isArray(item.heard) && item.heard.every(h => typeof h === 'string'))
          .map(item => ({ word: item.word, heard: [...item.heard] }))
      : [];
    const declined = Array.isArray(raw.declined)
      ? raw.declined
          .filter(item => item && typeof item.word === 'string' && typeof item.heard === 'string')
          .map(item => ({ word: item.word, heard: item.heard }))
          .slice(-MAX_DECLINED)
      : [];
    return { words, declined };
  } catch {
    return { words: [], declined: [] };
  }
}

function writeStore(file, store) {
  const dir = path.dirname(file);
  fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
  const tmp = `${file}.tmp`;
  fs.writeFileSync(tmp, `${JSON.stringify({ words: store.words, declined: store.declined })}\n`, { mode: 0o600 });
  fs.renameSync(tmp, file);
}

const cleanTerm = value => String(value ?? '').trim().replace(/\s+/g, ' ');

export function listCustomWords() {
  const file = resolveWordsFile();
  if (!file) {
    return {
      error: 'No Yap installation was found on this computer. Install Yap for Mac or Windows from https://yapapp.cc/voice-coding to use local custom Words.',
    };
  }
  const { words } = readStore(file);
  return { words, file };
}

export function addCustomWords(entries) {
  const file = resolveWordsFile();
  if (!file) {
    return {
      error: 'No Yap installation was found on this computer. Install Yap for Mac or Windows from https://yapapp.cc/voice-coding to save local custom Words.',
    };
  }
  const store = readStore(file);
  const added = [];
  const updated = [];
  const skipped = [];

  for (const entry of entries) {
    const word = cleanTerm(typeof entry === 'string' ? entry : entry?.word);
    if (!word || word.length > MAX_WORD_LENGTH) {
      skipped.push(word || '(empty)');
      continue;
    }
    const rawHeard = Array.isArray(entry?.heard) ? entry.heard : [];
    const heard = [...new Set(
      rawHeard
        .map(cleanTerm)
        .filter(h => h.length > 0 && h.length <= MAX_WORD_LENGTH && h.toLowerCase() !== word.toLowerCase()),
    )];

    const idx = store.words.findIndex(item => item.word.toLowerCase() === word.toLowerCase());
    if (idx >= 0) {
      const existing = store.words[idx];
      let changed = false;
      for (const h of heard) {
        if (!existing.heard.some(prev => prev.toLowerCase() === h.toLowerCase())) {
          existing.heard.push(h);
          changed = true;
        }
      }
      if (changed) updated.push(existing.word);
      else skipped.push(existing.word);
    } else {
      store.words.push({ word, heard });
      added.push(word);
    }
  }

  if (added.length || updated.length) {
    writeStore(file, store);
  }
  return { added, updated, skipped, total: store.words.length, file };
}
