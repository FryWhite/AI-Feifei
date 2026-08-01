import test from 'node:test';
import assert from 'node:assert/strict';

import {
  chatFailureMessage,
  parseSseEvent,
  streamDeepSeek,
} from '../js/deepseek.js';

test('SSE parser separates reasoning and answer chunks', () => {
  assert.deepEqual(
    parseSseEvent('data: {"choices":[{"delta":{"reasoning_content":"思考"}}]}'),
    { kind: 'reasoning', text: '思考' },
  );
  assert.deepEqual(
    parseSseEvent('data: {"choices":[{"delta":{"content":"回答"}}]}'),
    { kind: 'content', text: '回答' },
  );
  assert.equal(parseSseEvent('data: [DONE]'), null);
});

test('stream request sends user key and enables streaming', async () => {
  let captured;
  const fetchImpl = async (url, options) => {
    captured = { url, options };
    const encoder = new TextEncoder();
    return new Response(
      new ReadableStream({
        start(controller) {
          controller.enqueue(encoder.encode(
            'data: {"choices":[{"delta":{"content":"你好"}}]}\n\n',
          ));
          controller.enqueue(encoder.encode('data: [DONE]\n\n'));
          controller.close();
        },
      }),
      { status: 200 },
    );
  };

  const chunks = [];
  for await (const chunk of streamDeepSeek({
    apiKey: 'secret',
    messages: [{ role: 'user', content: '嗨' }],
    fetchImpl,
  })) {
    chunks.push(chunk);
  }

  assert.equal(captured.url, 'https://api.deepseek.com/chat/completions');
  assert.equal(captured.options.headers.Authorization, 'Bearer secret');
  assert.equal(JSON.parse(captured.options.body).stream, true);
  assert.deepEqual(chunks, [{ kind: 'content', text: '你好' }]);
});

test('HTTP errors map to friendly Chinese messages', () => {
  assert.match(chatFailureMessage(401), /API Key/);
  assert.match(chatFailureMessage(402), /余额/);
  assert.match(chatFailureMessage(429), /频繁/);
  assert.match(chatFailureMessage(500), /暂时/);
});
