// Local custom vocabulary (Words) for the Yap desktop app (Mac and Windows).
// Reads and updates custom-words.json strictly on this computer using atomic 0600 writes
// that preserve existing entries, unrecognized fields, and all declined proposals. Zero network requests.
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const MAX_WORD_LENGTH = 80;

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
  let latest = 0;
  for (const rel of [
    'custom-words.json',
    path.join('dictation-history', 'history.sqlite'),
    path.join('dictation-history', 'history.sqlite-wal'),
    path.join('dictation-history', 'history.sqlite-shm'),
    '.',
  ]) {
    try {
      const mtime = fs.statSync(path.join(dir, rel)).mtimeMs;
      if (mtime > latest) latest = mtime;
    } catch {
      continue;
    }
  }
  return latest;
}

export function resolveWordsFile() {
  if (process.env.YAP_WORDS_FILE) return process.env.YAP_WORDS_FILE;
  const existing = yapDataDirs().filter(dir => fs.existsSync(dir));
  if (!existing.length) return null;
  existing.sort((a, b) => dirMtime(b) - dirMtime(a));
  return path.join(existing[0], 'custom-words.json');
}

function isPlainObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function readStore(file) {
  if (!fs.existsSync(file)) return { extra: {}, words: [], declined: [] };
  const text = fs.readFileSync(file, 'utf8');
  if (!text.trim()) {
    throw new Error('Existing custom-words.json is empty; aborting to prevent vocabulary loss.');
  }
  let raw;
  try {
    raw = JSON.parse(text);
  } catch (err) {
    throw new Error(`Existing custom-words.json contains invalid JSON (${err.message}); aborting to prevent vocabulary loss.`);
  }
  if (!isPlainObject(raw)) {
    throw new Error('Existing custom-words.json must contain a JSON object; aborting to prevent vocabulary loss.');
  }
  if (raw.words !== undefined && !Array.isArray(raw.words)) {
    throw new Error('Existing custom-words.json has a non-array "words" field; aborting to prevent vocabulary loss.');
  }
  if (raw.declined !== undefined && !Array.isArray(raw.declined)) {
    throw new Error('Existing custom-words.json has a non-array "declined" field; aborting to prevent vocabulary loss.');
  }
  const extra = {};
  for (const [k, v] of Object.entries(raw)) {
    if (k !== 'words' && k !== 'declined') extra[k] = v;
  }
  const words = (raw.words || []).map((item, idx) => {
    if (!isPlainObject(item) || typeof item.word !== 'string') {
      throw new Error(`Existing custom-words.json has an invalid word entry at index ${idx}; aborting.`);
    }
    return { ...item, word: item.word, heard: Array.isArray(item.heard) ? [...item.heard] : [] };
  });
  const declined = Array.isArray(raw.declined) ? raw.declined.map(d => (isPlainObject(d) ? { ...d } : d)) : [];
  return { extra, words, declined };
}

function writeStore(file, store) {
  const dir = path.dirname(file);
  fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
  const tmp = `${file}.${crypto.randomUUID()}.tmp`;
  const payload = { ...store.extra, words: store.words, declined: store.declined };
  try {
    fs.writeFileSync(tmp, `${JSON.stringify(payload)}\n`, { mode: 0o600 });
    fs.renameSync(tmp, file);
  } catch (err) {
    try { fs.rmSync(tmp, { force: true }); } catch {}
    throw err;
  }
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
