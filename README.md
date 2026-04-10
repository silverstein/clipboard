# clipboard

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**`Cmd-V` for AI agents.** Copy something, type `/paste`, your agent sees it. That's the whole thing.

Born from SSH'ing into a Mac from an iPhone (Termius + tmux + Tailscale). Coding agents have `/copy` to grab their output, but it lands on the remote machine's clipboard, not your phone. You're staring at text you can't select, on a device that can't paste, describing a screenshot in words like a caveman. This fixes that.

```
you:   [screenshots an error in the browser, Cmd-Shift-Ctrl-4]
you:   /paste fix this
agent: [reads clipboard → exports the screenshot → looks at it → explains the fix]
```

### Works with

<p align="center">
  <a href="#claude-code">Claude Code</a> &bull;
  <a href="#codex">Codex</a> &bull;
  <a href="#any-agent">Any agent that can run a shell command</a>
</p>

## Install

### Claude Code

```bash
mkdir -p ~/.claude/commands
curl -fsSL https://raw.githubusercontent.com/silverstein/clipboard/main/.claude/commands/paste.md \
  -o ~/.claude/commands/paste.md
```

Now you have `/paste`:

```
/paste                    # Show what's on the clipboard
/paste fix this           # Paste + act on it
/paste explain            # Paste + explain what it is
/paste turn into bullets  # Paste + transform
```

### Codex

```bash
mkdir -p ~/.agents/skills/clipboard/{scripts,agents}
curl -fsSL https://raw.githubusercontent.com/silverstein/clipboard/main/clipboard.py \
  -o ~/.agents/skills/clipboard/scripts/clipboard.py
curl -fsSL https://raw.githubusercontent.com/silverstein/clipboard/main/SKILL.md \
  -o ~/.agents/skills/clipboard/SKILL.md
curl -fsSL https://raw.githubusercontent.com/silverstein/clipboard/main/openai.yaml \
  -o ~/.agents/skills/clipboard/agents/openai.yaml
chmod +x ~/.agents/skills/clipboard/scripts/clipboard.py
```

### Any agent

It's one Python script. If your agent can run shell commands, it can use this:

```bash
python3 clipboard.py latest --json    # What's on the clipboard?
python3 clipboard.py latest           # Just give me the text
python3 clipboard.py save-image --output /tmp/clipboard.png  # Export image
```

## What it handles

| You copied | Agent gets |
|---|---|
| Text, code, a URL, an error | The text, verbatim |
| A screenshot (Cmd-Shift-Ctrl-4, or CleanShot) | Exported to PNG, agent sees it visually (Claude is multimodal) |
| A file in Finder | The file path (+ whether it's a directory) |
| Nothing | Told the clipboard is empty |

Detection order: text → image → file → empty. Text first because that's what you paste 90% of the time.

## Requirements

- macOS (reads the native pasteboard via `pbpaste` and `osascript`)
- Python 3 (already on your Mac)
- `brew install pngpaste` (only needed for image/screenshot paste)

## How it works

```
Cmd-C (you copy something)
        │
        ▼
  clipboard.py
        │
        ├── text?  → pbpaste → raw text to agent
        ├── image? → pngpaste → /tmp/clipboard.png → agent views it
        ├── file?  → osascript "clipboard as alias" → POSIX path
        └── empty? → "clipboard is empty"
```

~140 lines of Python. Zero dependencies. No clipboard history daemon, no polling, no Electron app. Reads the pasteboard once and returns what's there. If you want clipboard history, that's what [Raycast](https://www.raycast.com/) is for.

## FAQ

**Why not just describe what I copied to the agent?**
You can. But try describing a browser error screenshot accurately. Or a 200-line stack trace. The agent sees the original, not your paraphrase. And when you're SSH'd in from a phone, you often *can't* paste at all.

**What about Universal Clipboard (Apple Handoff)?**
It works when it works. Which is about 60% of the time, and never when you need it. This reads the pasteboard on the machine the agent is running on. No Handoff required.

**Does this work on Linux/Windows?**
Not yet. PRs welcome. `xclip`/`xsel` on Linux, `powershell Get-Clipboard` on Windows. Same detection logic, different system commands.

**Why a separate repo for 140 lines?**
Because every agent needs this and nobody's built it yet. Also, 140 lines that work > 14,000 lines that don't.

## License

MIT
