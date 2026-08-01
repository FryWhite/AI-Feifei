const DEFAULT_ENDPOINT = 'https://api.deepseek.com/chat/completions';

export function parseSseEvent(line) {
  if (!line.startsWith('data:')) return null;
  const payload = line.slice(5).trim();
  if (!payload || payload === '[DONE]') return null;
  let parsed;
  try {
    parsed = JSON.parse(payload);
  } catch {
    return null;
  }
  const delta = parsed?.choices?.[0]?.delta;
  if (delta?.reasoning_content) {
    return { kind: 'reasoning', text: delta.reasoning_content };
  }
  if (delta?.content) return { kind: 'content', text: delta.content };
  return null;
}

export function chatFailureMessage(status) {
  if (status === 401 || status === 403) return 'API Key 无效，请检查后重试。';
  if (status === 402) return 'DeepSeek 账户余额不足，请充值后重试。';
  if (status === 408) return '请求超时了，请稍后再试。';
  if (status === 429) return '请求太频繁，请稍后再试。';
  return '菲菲暂时无法连接到 AI，请稍后再试。';
}

export async function* streamDeepSeek({
  apiKey,
  messages,
  signal,
  fetchImpl = globalThis.fetch,
}) {
  if (!apiKey?.trim()) throw new Error('还没有设置 DeepSeek API Key。');

  let response;
  try {
    response = await fetchImpl(DEFAULT_ENDPOINT, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${apiKey.trim()}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model: 'deepseek-v4-flash',
        messages,
        temperature: 0.8,
        max_tokens: 800,
        stream: true,
      }),
      signal,
    });
  } catch (error) {
    if (error?.name === 'AbortError') throw error;
    throw new Error('网络连接失败，请检查网络。');
  }

  if (!response.ok) throw new Error(chatFailureMessage(response.status));
  if (!response.body) throw new Error('浏览器无法读取流式回答，请更换浏览器重试。');

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  try {
    while (true) {
      const { value, done } = await reader.read();
      buffer += decoder.decode(value ?? new Uint8Array(), { stream: !done });
      const lines = buffer.split(/\r?\n/);
      buffer = lines.pop() ?? '';
      for (const line of lines) {
        const chunk = parseSseEvent(line.trim());
        if (chunk) yield chunk;
      }
      if (done) break;
    }
    const lastChunk = parseSseEvent(buffer.trim());
    if (lastChunk) yield lastChunk;
  } finally {
    reader.releaseLock();
  }
}
