---
name: clipboard
description: Read the current macOS clipboard and use it in the task. Use when the user asks to paste from the clipboard, inspect clipboard contents, pull in the latest copied text, or work with an image currently on the macOS pasteboard.
---

# Clipboard

Use this skill to pull the current macOS pasteboard contents into the task without relying on synthetic keypresses.

The shared helper lives at `scripts/clipboard.py`. Prefer reading the clipboard directly instead of simulating `Cmd-V`; direct reads are more reliable in terminal and agent contexts because they do not depend on window focus.

## Quick Start

- Inspect the current clipboard item:
  ```bash
  python3 ~/.agents/skills/clipboard/scripts/clipboard.py latest --json
  ```
- Output raw clipboard text exactly:
  ```bash
  python3 ~/.agents/skills/clipboard/scripts/clipboard.py latest
  ```
- Save a clipboard image to disk:
  ```bash
  python3 ~/.agents/skills/clipboard/scripts/clipboard.py save-image --output /tmp/clipboard.png
  ```

## Workflow

1. Run `latest --json` first to determine what is currently on the clipboard.
2. If `kind` is `text`, use the `text` field or run `latest` for the exact raw text.
3. If `kind` is `image`, export it with `save-image --output ...` and then inspect or attach the file as appropriate for the host environment. If the host has an image-reading tool, use it so the image is actually visible to the agent.
4. If `kind` is `file`, treat the returned path as the pasted item instead of trying to read file contents automatically.
5. If `kind` is `empty`, say that the clipboard is empty or unreadable.

## Response Rules

- Prefer direct pasteboard reads over simulated keystrokes.
- For text clipboard content, preserve the original text unless light formatting clearly improves readability.
- For code, JSON, logs, or stack traces, prefer fenced code blocks.
- For a single URL, it is fine to return the URL plainly.
- If the surrounding conversation makes the user's next step obvious, continue with that task after pulling in the clipboard contents.
- If the clipboard contains an image, export it, use the host's image inspection tool when available, then describe what you found.
- If the clipboard contains a Finder-copied file, return the path and use that file as the primary input only when the user asks for a follow-up action.

## Limitations

- This skill reads the current clipboard item only.
- macOS does not provide a built-in recent clipboard history API, so "last 5 clipboard items" needs a separate watcher or clipboard manager. Treat that as a follow-up feature, not something this skill can promise today.
- Image export depends on `pngpaste`, which is installed on this machine. If it is missing elsewhere, explain that image export support needs `pngpaste`.
