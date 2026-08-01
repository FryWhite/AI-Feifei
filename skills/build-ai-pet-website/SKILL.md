---
name: build-ai-pet-website
description: Use when creating or converting a mobile-friendly AI pet, character chatbot, desktop-pet web edition, or GitHub Pages site from PNG animation frames, a persona prompt, and a configurable LLM provider.
---

# Build AI Pet Website

## Overview

Build a character-led, mobile-friendly chat website while treating character art, persona, model protocol, reasoning visibility and visual theme as project inputs. Preserve a tested interaction and security core across characters.

## Resolve the contract

Inspect every supplied image, document and existing implementation before coding. Read [references/project-contract.md](references/project-contract.md), then resolve its variable inputs from evidence. Ask only for a missing choice that materially changes architecture; otherwise state the assumption and proceed.

Run the asset inspector early:

```powershell
python scripts/inspect_pet_assets.py <asset-directory> --output pet-assets.json
```

If `talk` or `click` is absent, agree on a fallback or generate/request assets; never silently pretend an idle sequence is a distinct action.

## Select architecture safely

Default to a no-build static HTML/CSS/JavaScript site for GitHub Pages. Use a framework only when existing code or user requirements justify its build complexity.

Read [references/provider-and-hosting.md](references/provider-and-hosting.md) and pass its browser CORS gate before implementing direct API calls. A static host cannot conceal a shared provider key. If direct CORS fails, stop the static-only deployment decision and obtain approval for a suitable backend.

Keep provider-specific request and stream parsing behind one adapter. Configure reasoning as `display`, `hide`, or `unsupported`; do not render an empty reasoning section for unsupported models.

## Implement test-first

Write failing tests before each behavior. Build these separable layers:

1. An animation controller for numeric frame ordering, preload, `idle`, one-shot `click`, and busy `talk`.
2. A provider adapter for request construction, stream framing, reasoning/content deltas, structured errors and abort.
3. A conversation store that commits an assistant message only after complete success.
4. A settings store with session-only key storage by default and explicit device persistence.
5. A chat controller that owns send, stop, generation tokens, animation transitions and recovery.
6. A responsive UI that renders state but does not call the network layer directly.

Use the fixed invariants in the project contract as acceptance tests. Derive colors and decorative details from the character when the user leaves the theme open, while maintaining readable contrast, touch targets and reduced-motion behavior.

## Verify and deploy

Read and execute [references/quality-gates.md](references/quality-gates.md). At minimum run the project tests, syntax/static checks, the reusable validator, and a repository-wide secret scan:

```powershell
python scripts/validate_pet_project.py <website-directory>
```

Initialize or reuse Git only with the user's repository in scope. Confirm the remote and branch before pushing. For GitHub Pages, publish the intended web directory with least-privilege Actions permissions. Add schedules only when explicitly requested and explain that Pages does not require keep-alive refreshes.

Verify the live URL independently after deployment. Hand off the URL, local paths, commands and results, storage/security behavior, provider assumptions and known limitations.

## Non-negotiable failures

- Do not commit API keys, signing values or provider secrets.
- Do not claim a static site can proxy or protect a shared secret.
- Do not assume “OpenAI compatible” includes browser CORS or reasoning fields.
- Do not save stopped or failed partial assistant text into conversation context.
- Do not allow stale stream events to mutate the current UI.
- Do not make the theme or provider adapter so character-specific that the stable controllers cannot be reused.
