import { PetAnimator } from './animation.js';
import { SYSTEM_PROMPT } from './character.js';
import { streamDeepSeek } from './deepseek.js';
import { KeyStore } from './settings.js';

const elements = {
  petButton: document.querySelector('#pet-button'),
  petImage: document.querySelector('#pet-image'),
  status: document.querySelector('#connection-status'),
  messages: document.querySelector('#messages'),
  note: document.querySelector('#chat-note'),
  form: document.querySelector('#chat-form'),
  input: document.querySelector('#chat-input'),
  send: document.querySelector('#send-button'),
  clearChat: document.querySelector('#clear-chat'),
  dialog: document.querySelector('#settings-dialog'),
  settingsForm: document.querySelector('#settings-form'),
  openSettings: document.querySelector('#open-settings'),
  closeSettings: document.querySelector('#close-settings'),
  apiKey: document.querySelector('#api-key'),
  remember: document.querySelector('#remember-key'),
  toggleKey: document.querySelector('#toggle-key'),
  clearKey: document.querySelector('#clear-key'),
};

const animator = new PetAnimator(elements.petImage);
const keyStore = new KeyStore();
const conversation = [];
let activeController = null;
let requestSequence = 0;
let busy = false;

function scrollToLatest() {
  elements.messages.scrollTop = elements.messages.scrollHeight;
}

function addMessage(text, role) {
  const article = document.createElement('article');
  article.className = `message ${role}`;
  if (role === 'assistant') {
    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    avatar.textContent = '菲';
    article.append(avatar);
  }
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  article.append(bubble);
  elements.messages.append(article);
  scrollToLatest();
}

function addResponseBlock() {
  const article = document.createElement('article');
  article.className = 'message assistant';
  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = '菲';
  const block = document.createElement('div');
  block.className = 'response-block';
  const details = document.createElement('details');
  details.className = 'reasoning';
  details.open = true;
  const summary = document.createElement('summary');
  summary.textContent = '思考过程';
  const reasoning = document.createElement('pre');
  reasoning.className = 'reasoning-text';
  reasoning.textContent = '正在认真想…';
  const answer = document.createElement('div');
  answer.className = 'bubble';
  answer.hidden = true;
  details.append(summary, reasoning);
  block.append(details, answer);
  article.append(avatar, block);
  elements.messages.append(article);
  scrollToLatest();
  return { details, reasoning, answer };
}

function setBusy(nextBusy) {
  busy = nextBusy;
  elements.input.disabled = nextBusy;
  elements.send.dataset.busy = String(nextBusy);
  elements.send.textContent = nextBusy ? '停止回答' : '发送';
  if (!nextBusy) elements.input.focus();
}

function openSettings() {
  const saved = keyStore.load();
  elements.apiKey.value = saved.apiKey;
  elements.remember.checked = saved.remembered;
  elements.dialog.showModal();
  elements.apiKey.focus();
}

function stopResponse() {
  if (!busy) return;
  requestSequence += 1;
  activeController?.abort();
  activeController = null;
  setBusy(false);
  animator.stopTalking();
  elements.status.textContent = '在线 · 等你来聊天';
  elements.note.textContent = '回答已停止，已显示的残缺内容不会进入后续对话。';
}

async function sendMessage(text) {
  const { apiKey } = keyStore.load();
  if (!apiKey) {
    elements.note.textContent = '请先填写自己的 DeepSeek API Key。';
    openSettings();
    return;
  }

  addMessage(text, 'user');
  conversation.push({ role: 'user', content: text });
  const response = addResponseBlock();
  const controller = new AbortController();
  activeController = controller;
  requestSequence += 1;
  const requestId = requestSequence;
  let reasoningText = '';
  let answerText = '';
  setBusy(true);
  animator.startTalking();
  elements.status.textContent = '正在思考…';
  elements.note.textContent = '';

  try {
    for await (const chunk of streamDeepSeek({
      apiKey,
      signal: controller.signal,
      messages: [
        { role: 'system', content: SYSTEM_PROMPT },
        ...conversation,
      ],
    })) {
      if (requestId !== requestSequence) return;
      if (chunk.kind === 'reasoning') {
        reasoningText += chunk.text;
        response.reasoning.textContent = reasoningText;
      } else {
        if (!answerText) {
          response.details.open = false;
          response.answer.hidden = false;
          elements.status.textContent = '正在回答…';
        }
        answerText += chunk.text;
        response.answer.textContent = answerText;
      }
      scrollToLatest();
    }
    if (requestId !== requestSequence) return;
    if (!answerText.trim()) throw new Error('菲菲没有收到有效回答，请重试。');
    conversation.push({ role: 'assistant', content: answerText.trim() });
  } catch (error) {
    if (requestId !== requestSequence || error?.name === 'AbortError') return;
    elements.note.textContent = `⚠ ${error?.message ?? '请求失败，请稍后重试。'}`;
  } finally {
    if (requestId === requestSequence) {
      activeController = null;
      setBusy(false);
      animator.stopTalking();
      elements.status.textContent = '在线 · 等你来聊天';
    }
  }
}

elements.petButton.addEventListener('click', () => animator.click());
elements.openSettings.addEventListener('click', openSettings);
elements.closeSettings.addEventListener('click', () => elements.dialog.close());
elements.dialog.addEventListener('click', (event) => {
  if (event.target === elements.dialog) elements.dialog.close();
});
elements.toggleKey.addEventListener('click', () => {
  const revealing = elements.apiKey.type === 'password';
  elements.apiKey.type = revealing ? 'text' : 'password';
  elements.toggleKey.textContent = revealing ? '隐藏' : '显示';
});
elements.clearKey.addEventListener('click', () => {
  keyStore.clear();
  elements.apiKey.value = '';
  elements.remember.checked = false;
  elements.note.textContent = '已清除这台设备中保存的 API Key。';
});
elements.settingsForm.addEventListener('submit', (event) => {
  event.preventDefault();
  const apiKey = elements.apiKey.value.trim();
  if (!apiKey) {
    elements.apiKey.setCustomValidity('请填写 DeepSeek API Key');
    elements.apiKey.reportValidity();
    return;
  }
  elements.apiKey.setCustomValidity('');
  keyStore.save(apiKey, elements.remember.checked);
  elements.dialog.close();
  elements.note.textContent = elements.remember.checked
    ? 'Key 已保存在此设备。'
    : 'Key 只会保留到当前浏览器会话结束。';
});
elements.clearChat.addEventListener('click', () => {
  stopResponse();
  conversation.length = 0;
  elements.messages.querySelectorAll('.message:not(.welcome-message)').forEach((node) => node.remove());
  elements.note.textContent = '本次对话已清空。';
});
elements.form.addEventListener('submit', (event) => {
  event.preventDefault();
  if (busy) {
    stopResponse();
    return;
  }
  const text = elements.input.value.trim();
  if (!text) return;
  elements.input.value = '';
  sendMessage(text);
});
elements.input.addEventListener('keydown', (event) => {
  if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
    event.preventDefault();
    elements.form.requestSubmit();
  }
});

animator.preload().finally(() => animator.start());
if (!keyStore.load().apiKey) {
  elements.note.textContent = '首次聊天前，请在右上角设置自己的 DeepSeek API Key。';
}
