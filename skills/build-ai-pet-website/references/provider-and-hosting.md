# Provider and hosting decisions

## Browser-direct API gate

Before choosing a static-only architecture, test the exact production endpoint with an `OPTIONS` preflight that represents the target page origin, method and headers. Confirm all of these:

- The origin is allowed.
- The request method is allowed.
- `Authorization` and `Content-Type` are allowed when used.
- The real streaming `POST` is readable by browser JavaScript.

Documentation saying “OpenAI compatible” does not prove browser CORS support. If the gate fails, GitHub Pages alone cannot fix it. Explain the constraint and request approval for a China-accessible backend; do not select Cloudflare when the intended users cannot conveniently access it.

## Adapter contract

An adapter exposes `streamChat({messages, signal, onReasoning, onContent})`. It owns URL construction, authentication, request JSON, stream framing, delta extraction, finish detection and provider error mapping.

For OpenAI-compatible SSE, parse complete `data:` events across arbitrary byte boundaries, ignore keep-alives, stop at `[DONE]`, and map content from the configured field. Reasoning may arrive as `reasoning_content`, another vendor field, or not at all.

- `display`: render reasoning in a separate collapsible region.
- `hide`: parse or ignore reasoning without exposing it.
- `unsupported`: do not create an empty reasoning UI.

Never infer a reasoning field from model marketing. Verify it from API documentation or an actual sanitized response.

## Key policy

Use a password input. Default to `sessionStorage`; persist to `localStorage` only after an explicit “remember this device” choice. Provide a clear action. Warn that browser storage is readable by scripts running on the same origin and is unsuitable on shared devices.

## GitHub Pages

Prefer a small static HTML/CSS/JavaScript site unless the user requests a framework. Publish only the site directory. Run tests before deployment and restrict workflow permissions. Scheduled redeployment is optional and must be explicitly requested; Pages does not sleep when idle.
