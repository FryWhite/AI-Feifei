# AI Desktop Pet Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and package a draggable Windows AI desktop pet using the supplied animation frames and DeepSeek chat.

**Architecture:** A PySide6 application owns separate pet and chat-card windows. Focused modules handle configuration, ordered frame discovery, animation state, DeepSeek requests, Windows startup registration, and packaging paths.

**Tech Stack:** Python 3.11+, PySide6, OpenAI Python SDK, platformdirs, pytest, pytest-qt, PyInstaller

## Global Constraints

- Target Windows 10 and Windows 11.
- Default rendered pet height is 240 px; preserve aspect ratio and transparency.
- Keep the UI responsive by performing all API calls outside the GUI thread.
- Never store an API key in source control or inside the executable.
- Preserve the supplied `actions/<name>/<name>_<index>.png` layout.
- Request the final character name and system prompt before live API acceptance.

---

### Task 1: Project Foundation, Paths, and Configuration

**Files:**
- Create: `pyproject.toml`
- Create: `src/aipet/__init__.py`
- Create: `src/aipet/paths.py`
- Create: `src/aipet/settings.py`
- Create: `tests/test_paths.py`
- Create: `tests/test_settings.py`

**Interfaces:**
- Produces: `resource_path(relative: str) -> Path`
- Produces: `SettingsStore.load() -> AppSettings`
- Produces: `SettingsStore.save(settings: AppSettings) -> None`
- Produces: immutable `AppSettings` defaults for size, position, topmost, startup, API URL, model, and API key.

- [ ] Write tests that assert development and PyInstaller resource resolution, default settings, JSON round-trip, invalid-file fallback, and API-key storage under the per-user application-data directory.
- [ ] Run `pytest tests/test_paths.py tests/test_settings.py -v` and confirm the missing modules fail.
- [ ] Add package metadata and dependencies, implement `resource_path`, typed settings, atomic settings writes, and safe fallback for malformed configuration.
- [ ] Re-run the focused tests and confirm they pass.
- [ ] If a Git repository is initialized, commit with `feat: add project settings and resource paths`.

### Task 2: Frame Discovery and Animation State

**Files:**
- Create: `src/aipet/animation.py`
- Create: `tests/test_animation.py`

**Interfaces:**
- Consumes: `resource_path(relative: str) -> Path`
- Produces: `discover_frames(action: str) -> list[Path]`
- Produces: `AnimationState.advance(elapsed_ms: int) -> bool`, `reset() -> None`, and `frame_index: int`

- [ ] Write tests for numeric frame ordering, rejection of gaps/missing actions, looping idle/talk animations, and one-shot click completion.
- [ ] Run `pytest tests/test_animation.py -v` and confirm failure.
- [ ] Implement strict ordered discovery and a GUI-independent animation state machine using accumulated elapsed time.
- [ ] Re-run the animation tests and confirm they pass.
- [ ] If Git is available, commit with `feat: add animation loading and state machine`.

### Task 3: Transparent Pet Window and Arbitrary Dragging

**Files:**
- Create: `src/aipet/pet_window.py`
- Create: `tests/test_pet_window.py`

**Interfaces:**
- Consumes: discovered frame paths and `AppSettings`
- Produces: `PetWindow.clicked`, `PetWindow.position_changed(QPoint)`, `PetWindow.context_menu_requested(QPoint)`
- Produces: `PetWindow.set_action(name: str)`, `set_pet_height(height: int)`, and `ensure_visible()`

- [ ] Write Qt tests for transparent/topmost flags, proportional 240 px scaling, bottom-center alignment, click emission, drag threshold, free placement, drag-without-click, and minimum visible bounds.
- [ ] Run `pytest tests/test_pet_window.py -v` with `QT_QPA_PLATFORM=offscreen` and confirm failure.
- [ ] Implement the frameless translucent window, alpha-aware rendering, timer-driven actions, movement threshold, multi-monitor geometry handling, and persisted position signal.
- [ ] Re-run the focused Qt tests and visually smoke-test all supplied action frames on Windows.
- [ ] If Git is available, commit with `feat: add draggable transparent pet window`.

### Task 4: Adjacent Chat Card and Conversation State

**Files:**
- Create: `src/aipet/chat_card.py`
- Create: `src/aipet/conversation.py`
- Create: `tests/test_chat_card.py`
- Create: `tests/test_conversation.py`

**Interfaces:**
- Produces: `ChatCard.message_submitted(str)` and `ChatCard.settings_requested`
- Produces: `ChatCard.show_loading()`, `show_reply(text: str)`, `show_error(text: str)`, and `place_near(pet_geometry: QRect)`
- Produces: `Conversation.append(role: str, content: str)` and `messages(system_prompt: str) -> list[dict[str, str]]`

- [ ] Write tests for blank-message rejection, send/loading states, reply rendering, side selection near screen edges, geometry clamping, bounded in-memory history, and clearing on process exit.
- [ ] Run the focused tests and confirm failure.
- [ ] Implement the compact card, message transcript, multiline input, send/close controls, incremental reply display, placement policy, and a bounded recent-turn conversation model.
- [ ] Re-run the focused tests and manually check keyboard focus, Enter-to-send, Shift+Enter newline, and Chinese text rendering.
- [ ] If Git is available, commit with `feat: add adjacent chat card`.

### Task 5: DeepSeek Client and Background Requests

**Files:**
- Create: `src/aipet/deepseek.py`
- Create: `src/aipet/chat_worker.py`
- Create: `tests/test_deepseek.py`
- Create: `tests/test_chat_worker.py`

**Interfaces:**
- Produces: `DeepSeekClient.chat(messages: list[dict[str, str]]) -> str`
- Produces: `ChatWorker.succeeded(str)` and `ChatWorker.failed(ChatError)`
- Produces: `ChatError.kind` values `missing_key`, `auth`, `timeout`, `network`, `rate_limit`, `balance`, and `unknown`

- [ ] Obtain the character name and complete system prompt from the user and place them in local settings, not source.
- [ ] Write mocked tests for the official base URL/model, message payload, successful content extraction, timeout, connectivity, authentication, rate-limit, balance, malformed response, and GUI-thread responsiveness.
- [ ] Run the focused tests and confirm failure without making live API calls.
- [ ] Implement the OpenAI-compatible client, explicit timeouts, one retry for transient connectivity/server failures, normalized error mapping, and Qt thread-pool worker signals.
- [ ] Re-run mocked tests, then perform one user-authorized live request with the supplied API key and character prompt.
- [ ] If Git is available, commit with `feat: integrate DeepSeek chat`.

### Task 6: Tray, Context Menu, Settings, and Windows Startup

**Files:**
- Create: `src/aipet/startup.py`
- Create: `src/aipet/settings_dialog.py`
- Create: `src/aipet/tray.py`
- Create: `tests/test_startup.py`
- Create: `tests/test_settings_dialog.py`

**Interfaces:**
- Produces: `StartupManager.is_enabled() -> bool` and `set_enabled(enabled: bool) -> None`
- Produces: `SettingsDialog.settings_saved(AppSettings)`
- Produces: `TrayController` actions for chat, size, topmost, startup, API settings, about, and exit.

- [ ] Write tests with a mocked Windows registry for startup enable/disable/idempotency, settings validation, masked key display, and synchronized checked menu state.
- [ ] Run the focused tests and confirm failure.
- [ ] Implement current-user startup registration, the API/display settings dialog, shared tray/pet menus, about dialog, and explicit application exit.
- [ ] Re-run tests and manually verify registry state and tray behavior on Windows.
- [ ] If Git is available, commit with `feat: add tray settings and startup control`.

### Task 7: Application Orchestration

**Files:**
- Create: `src/aipet/app.py`
- Create: `main.py`
- Create: `tests/test_app.py`

**Interfaces:**
- Consumes: all prior modules.
- Produces: `AIPetApplication.run() -> int` and executable `main.py`.

- [ ] Write integration tests for startup without an API key, restored position, click-to-chat, drag-without-chat, request-to-talk-to-idle state flow, error recovery, settings propagation, and clean exit.
- [ ] Run `pytest tests/test_app.py -v` and confirm failure.
- [ ] Wire settings, windows, conversation, worker, tray, startup state, action transitions, persistence, and shutdown into one application coordinator.
- [ ] Run all tests with `pytest -v` and perform an offline Windows smoke test.
- [ ] If Git is available, commit with `feat: assemble desktop pet application`.

### Task 8: Packaging and Release Verification

**Files:**
- Create: `packaging/aipet.spec`
- Create: `README.md`
- Create: `scripts/build.ps1`
- Create: `tests/test_packaging.py`

**Interfaces:**
- Produces: `dist/AIPet/AIPet.exe` with bundled `actions` assets and no embedded user secrets.

- [ ] Write a packaging test that inspects the spec/build inputs for all action directories, windowed mode, package modules, and exclusion of local settings/API keys.
- [ ] Run the packaging test and confirm failure.
- [ ] Implement the PyInstaller spec, reproducible PowerShell build script, setup/configuration instructions, API-cost disclosure, startup/exit instructions, and troubleshooting notes.
- [ ] Run `pytest -v`, build the executable, launch it from `dist`, and verify transparency, all animations, arbitrary dragging, saved position, chat placement, offline errors, a live DS reply, tray exit, and startup toggle.
- [ ] Scan the release output for API-key text and confirm no secret is present.
- [ ] If Git is available, commit with `build: package Windows desktop pet`.

