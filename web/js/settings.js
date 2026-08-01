const KEY_NAME = 'feifei.deepseek.key';

export class KeyStore {
  constructor({ local = globalThis.localStorage, session = globalThis.sessionStorage } = {}) {
    this.local = local;
    this.session = session;
  }

  load() {
    const rememberedKey = this.local.getItem(KEY_NAME);
    if (rememberedKey) return { apiKey: rememberedKey, remembered: true };
    return {
      apiKey: this.session.getItem(KEY_NAME) ?? '',
      remembered: false,
    };
  }

  save(apiKey, remembered) {
    const cleanKey = apiKey.trim();
    this.clear();
    if (!cleanKey) return;
    (remembered ? this.local : this.session).setItem(KEY_NAME, cleanKey);
  }

  clear() {
    this.local.removeItem(KEY_NAME);
    this.session.removeItem(KEY_NAME);
  }
}
