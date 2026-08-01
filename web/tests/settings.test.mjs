import test from 'node:test';
import assert from 'node:assert/strict';

import { KeyStore } from '../js/settings.js';

class MemoryStorage {
  data = new Map();
  getItem(key) { return this.data.get(key) ?? null; }
  setItem(key, value) { this.data.set(key, String(value)); }
  removeItem(key) { this.data.delete(key); }
}

test('key is session-only by default', () => {
  const local = new MemoryStorage();
  const session = new MemoryStorage();
  const store = new KeyStore({ local, session });
  store.save('sk-session', false);

  assert.equal(session.getItem('feifei.deepseek.key'), 'sk-session');
  assert.equal(local.getItem('feifei.deepseek.key'), null);
  assert.deepEqual(store.load(), { apiKey: 'sk-session', remembered: false });
});

test('remember option moves key to local storage', () => {
  const local = new MemoryStorage();
  const session = new MemoryStorage();
  const store = new KeyStore({ local, session });
  store.save('sk-local', true);

  assert.equal(local.getItem('feifei.deepseek.key'), 'sk-local');
  assert.equal(session.getItem('feifei.deepseek.key'), null);
  assert.deepEqual(store.load(), { apiKey: 'sk-local', remembered: true });
});

test('clear removes key from both storage scopes', () => {
  const local = new MemoryStorage();
  const session = new MemoryStorage();
  const store = new KeyStore({ local, session });
  store.save('sk-local', true);
  store.clear();

  assert.deepEqual(store.load(), { apiKey: '', remembered: false });
});
