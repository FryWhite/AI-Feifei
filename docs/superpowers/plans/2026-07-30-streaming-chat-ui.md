# 菲菲流式聊天与界面优化 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为菲菲增加 V4 Flash 默认思考模式下的流式思考/回答、可取消请求、美化聊天界面、新角色提示词和开发日志，并重新打包可执行程序。

**Architecture:** DeepSeek 客户端以生成器产出“思考”和“回答”分片，Qt 后台任务持有可取消事件并通过带请求编号的信号更新主线程。聊天卡片负责气泡、折叠思考区和发送/停止状态，应用层负责请求生命周期与会话提交。

**Tech Stack:** Python 3.12、PySide6、OpenAI Python SDK 2.50、pytest、pytest-qt、PyInstaller

## Global Constraints

- 保留模型 `deepseek-v4-flash` 的服务端默认思考模式，不传关闭思考参数。
- 中文名为“菲菲”，英文名为“Fry”，组合显示为“菲菲 Fry”。
- 停止后保留已显示文字并标记，但不将残缺助手回复写入上下文。
- 所有新增或修复同步记录到根目录 `CHANGELOG.md`。

---

### Task 1: 角色提示词与开发日志

**Files:**
- Modify: `src/aipet/character.py`
- Modify: `tests/test_character.py`
- Create: `CHANGELOG.md`

**Interfaces:**
- Produces: `CHARACTER_NAME == "菲菲"` 和用户提供的完整 `SYSTEM_PROMPT`

- [ ] **Step 1: Write the failing test**

在 `tests/test_character.py` 断言角色名、Fry、Even、二次元与三次元关系规则均存在。

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m pytest tests/test_character.py -v`
Expected: FAIL，旧角色文本不匹配。

- [ ] **Step 3: Write minimal implementation**

用用户提供的完整提示词替换 `SYSTEM_PROMPT`，并新增 `CHANGELOG.md` 的 2026-07-30 条目。

- [ ] **Step 4: Run test to verify it passes**

Run: `.venv\Scripts\python.exe -m pytest tests/test_character.py tests/test_settings.py -v`
Expected: PASS。

### Task 2: DeepSeek 流式客户端

**Files:**
- Modify: `src/aipet/deepseek.py`
- Modify: `tests/test_deepseek.py`

**Interfaces:**
- Produces: `DeepSeekClient.chat_stream(messages, cancelled)`，逐个返回 `("reasoning" | "content", text)`。

- [ ] **Step 1: Write the failing tests**

构造流式 SDK 响应，验证 `stream=True`、思考与正文分片顺序，以及取消事件触发时关闭流。

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv\Scripts\python.exe -m pytest tests/test_deepseek.py -v`
Expected: FAIL，`chat_stream` 尚不存在。

- [ ] **Step 3: Write minimal implementation**

使用 `chat.completions.create(..., stream=True)`，读取 `delta.reasoning_content` 和 `delta.content`；在取消时关闭响应流；沿用现有错误映射。

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv\Scripts\python.exe -m pytest tests/test_deepseek.py -v`
Expected: PASS。

### Task 3: 美化且可停止的聊天卡片

**Files:**
- Modify: `src/aipet/chat_card.py`
- Modify: `tests/test_chat_card.py`

**Interfaces:**
- Produces: `stop_requested` 信号，以及 `begin_response`、`append_reasoning`、`append_reply`、`finish_response`、`stop_response`、`show_error` 状态方法。

- [ ] **Step 1: Write the failing tests**

验证空闲/生成状态、停止信号、流式追加、思考区自动折叠、停止标记及输入恢复。

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv\Scripts\python.exe -m pytest tests/test_chat_card.py -v`
Expected: FAIL，新接口尚不存在。

- [ ] **Step 3: Write minimal implementation**

用气泡布局、可折叠思考面板、状态标签和发送/停止复用按钮重构聊天卡片；实现 `Ctrl+Enter` 快捷发送与自动滚动。

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv\Scripts\python.exe -m pytest tests/test_chat_card.py -v`
Expected: PASS。

### Task 4: 请求生命周期与取消集成

**Files:**
- Modify: `src/aipet/app.py`
- Modify: `tests/test_conversation.py`
- Create: `tests/test_app_chat.py`

**Interfaces:**
- Consumes: `DeepSeekClient.chat_stream` 和 ChatCard 状态方法。
- Produces: 带请求编号的流式任务信号和应用级取消流程。

- [ ] **Step 1: Write the failing tests**

验证分片只更新当前请求、正常完成保存正式回复、取消不保存残缺回复、迟到信号被忽略。

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv\Scripts\python.exe -m pytest tests/test_app_chat.py -v`
Expected: FAIL，请求生命周期接口尚不存在。

- [ ] **Step 3: Write minimal implementation**

后台任务增加请求编号、取消事件和分片信号；应用保留活动任务强引用，停止时作废编号并恢复 UI。

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv\Scripts\python.exe -m pytest tests/test_app_chat.py tests/test_conversation.py -v`
Expected: PASS。

### Task 5: 全量验证与打包

**Files:**
- Modify: `README.md`
- Modify: `CHANGELOG.md`
- Rebuild: `dist/AI-Feifei/`

- [ ] **Step 1: Update documentation**

记录流式思考/回答、停止按钮、`Ctrl+Enter` 和最新角色设定。

- [ ] **Step 2: Run full tests**

Run: `.venv\Scripts\python.exe -m pytest -v`
Expected: 全部 PASS。

- [ ] **Step 3: Build executable**

Run: `powershell -ExecutionPolicy Bypass -File scripts/build.ps1`
Expected: `dist/AI-Feifei/AI-Feifei.exe` 构建成功。

- [ ] **Step 4: Verify packaged resources**

Run: `.venv\Scripts\python.exe -m pytest tests/test_packaging.py -v`
Expected: PASS，并确认可执行文件时间戳已更新。

