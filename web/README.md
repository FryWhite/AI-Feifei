# 菲菲 Fry · AI 网页宠物

无需安装的移动端网页宠物。网页由 GitHub Pages 托管，用户在自己的浏览器中填写 DeepSeek API Key，然后由浏览器直接调用 DeepSeek 官方 API。

## 本地运行

```powershell
cd web
node --test tests/*.test.mjs
python -m http.server 8000
```

打开 `http://localhost:8000`。不能直接双击 `index.html`，因为浏览器会限制本地文件加载 ES 模块。

## GitHub Pages 发布

当前生产仓库：`FryWhite/AI-Feifei`。首次 Pages 发布于 2026-08-01 启用。

1. 把整个项目推送到 GitHub，默认分支使用 `main`。
2. 进入仓库 `Settings → Pages`，在 `Build and deployment` 中选择 `GitHub Actions`。
3. 推送 `web/` 或工作流变更后，`.github/workflows/deploy-pages.yml` 会先运行测试，再发布 `web/`。
4. 发布地址通常是 `https://<用户名>.github.io/<仓库名>/`。

工作流还会按 UTC 时间每 5 小时重新测试并部署一次。GitHub Pages 本身不会休眠；此计划任务用于定期验证和刷新发布产物。

## Key 与隐私

- Key 默认写入 `sessionStorage`，关闭浏览器会话后清除。
- 只有主动勾选“记住此设备”时，Key 才写入 `localStorage`。
- Key 不会进入仓库、GitHub Actions、网站文件或聊天上下文。
- 消息和内置角色提示词由浏览器直接发往 `https://api.deepseek.com/chat/completions`。
- 浏览器扩展、恶意脚本或他人控制的设备可能读取浏览器存储，请勿在公共设备勾选记住。
