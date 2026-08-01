# Project contract

Read this before implementation. Record resolved values in a project document or config file; do not silently invent provider behavior.

## Variable inputs

| Area | Required decision |
|---|---|
| Character | Display name, system/persona prompt, language and greeting |
| Animation | Directories for `idle`, `click`, and `talk`; frame duration; missing-state fallback |
| LLM | Provider, endpoint, model, authentication header and request shape |
| Streaming | SSE, JSON lines, vendor protocol, or non-streaming response |
| Reasoning | `display`, `hide`, or `unsupported`; exact delta field mapping |
| Theme | Palette, typography mood, background treatment and density |
| Hosting | GitHub Pages or another user-approved target accessible to intended users |
| Secrets | User-supplied key, session-only default, optional device persistence |

Suggested portable JSON shape:

```json
{
  "character": {
    "name": "角色名",
    "systemPromptFile": "character.md",
    "greeting": "你好"
  },
  "animations": {
    "idle": {"path": "assets/idle", "frameMs": 180, "loop": true},
    "click": {"path": "assets/click", "frameMs": 100, "loop": false, "fallback": "idle"},
    "talk": {"path": "assets/talk", "frameMs": 120, "loop": true, "fallback": "idle"}
  },
  "llm": {
    "endpoint": "https://provider.example/v1/chat/completions",
    "model": "model-id",
    "protocol": "openai-sse",
    "reasoning": {"mode": "hide", "fields": ["reasoning_content"]}
  },
  "theme": {"primary": "#7357d8", "surface": "#fffafc", "mood": "soft"},
  "hosting": {"target": "github-pages"}
}
```

## Fixed behavioral invariants

- Numerically order and preload PNG frames; preserve aspect ratio without cropping.
- Loop `idle`; play `click` once; loop `talk` only while a request is active.
- After click, resume `talk` when busy, otherwise `idle`.
- UI never calls the transport directly; one controller coordinates request, cancellation, animation and messages.
- Abort on stop and reject late deltas using a request generation token.
- Keep partial text visible after stop, but append assistant content to context only after successful completion.
- A first content delta may collapse displayed reasoning; users can reopen it.
- Restore input and idle state after success, stop or error.
- Support touch, keyboard, Chinese input, narrow portrait and wide landscape layouts.
- Never embed a real API key in source, workflow variables or deployment artifacts.
