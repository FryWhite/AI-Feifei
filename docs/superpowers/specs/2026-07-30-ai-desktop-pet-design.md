# AI Desktop Pet Design

## Product

Build a Windows desktop pet from the supplied PNG sequences. The pet is a
transparent, always-on-top companion that can be dragged to any position,
chat through DeepSeek, and be distributed as a Windows executable.

## Architecture

- Use Python 3.11+ and PySide6 for transparent windows, animation, input,
  background API work, system tray integration, and Windows DPI support.
- Keep the pet window and adjacent chat card as separate top-level windows.
- Load action frames from `actions/<action>/<action>_<index>.png`.
- Keep network, configuration, animation, and UI responsibilities isolated.

## Pet Behavior

- Scale frames proportionally to a default height of 240 px and bottom-center
  frames with different widths. Never crop frames.
- Loop `idle`, play `click` once, and loop `talk` while waiting for and
  displaying a response.
- Allow dragging from any visible part of the pet to any position on any
  connected display. Do not snap to edges.
- Persist the last position. Keep a small visible portion on-screen so the pet
  cannot become permanently lost after dragging or monitor changes.
- Distinguish a click from a drag using movement threshold. A click plays the
  click animation and opens the chat card; a drag does neither.

## Chat and DeepSeek

- Show a compact chat card beside the pet, automatically choosing a side and
  clamping it to the current display's available geometry.
- Keep recent conversation context in memory for the current process only.
  Clear it on exit.
- Call DeepSeek through its HTTPS, OpenAI-compatible Chat Completions API in a
  background worker. Default base URL is `https://api.deepseek.com`; default
  model is `deepseek-v4-flash`.
- Store the API key in the current user's local application configuration,
  never in source code or the packaged executable.
- Before final DeepSeek integration, request the character name and complete
  character system prompt from the user.
- Keep animation and desktop behavior functional offline. Explain missing key,
  invalid credentials, timeout, connectivity, rate-limit, and account-balance
  failures in friendly Chinese UI messages.

## Menus and Settings

- Provide pet and tray menus for chat, display size, always-on-top, startup
  launch, API settings, about, and exit.
- Closing the chat card does not exit the application.
- Persist display size, always-on-top, startup preference, pet position, API
  base URL, and model.
- Implement startup launch for the current Windows user and keep menu state in
  sync with the actual OS setting.

## Packaging and Acceptance

- Package as a windowed Windows executable and include all action assets.
- Verify animation order, transparent rendering, click/drag separation,
  multi-monitor placement, position restoration, chat placement, responsive
  network behavior, error messages, tray exit, startup toggling, and packaged
  resource/config paths.

