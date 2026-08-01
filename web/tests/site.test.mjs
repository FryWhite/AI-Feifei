import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

test('page exposes pet, chat, stop, and settings controls', async () => {
  const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  for (const id of ['pet-image', 'chat-input', 'send-button', 'settings-dialog']) {
    assert.match(html, new RegExp(`id="${id}"`));
  }
  assert.match(html, /记住此设备/);
});

test('GitHub Pages workflow publishes the web directory', async () => {
  const workflow = await readFile(
    new URL('../../.github/workflows/deploy-pages.yml', import.meta.url),
    'utf8',
  );
  assert.match(workflow, /actions\/upload-pages-artifact/);
  assert.match(workflow, /path: web/);
  assert.match(workflow, /actions\/deploy-pages/);
  assert.match(workflow, /enablement: true/);
  assert.match(workflow, /cron: "0 \*\/5 \* \* \*"/);
});
