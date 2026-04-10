# clipboard

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**`Cmd-V` for AI agents.** Copy something, type `/paste`, your agent sees it. That's the whole thing.

AI agents can read files, search codebases, and write entire applications — but they can't read your clipboard. You're sitting there with an error screenshot you just copied, explaining it in words like some kind of caveman. This fixes that.

```
you:   /paste fix this
agent: [reads clipboard → sees your error screenshot → explains the fix]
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
| A screenshot | A PNG it can actually look at |
| A file in Finder | The file path (+ whether it's a directory) |
| Nothing | Told the clipboard is empty |

Detection order: text → image → file → empty. Text first because that's what you paste 90% of the time.

## Requirements

- **macOS** — this reads the native pasteboard via `pbpaste` and `osascript`
- **Python 3** — already on your Mac
- **pngpaste** — `brew install pngpaste` (only needed for image/screenshot paste)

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
You can. This is faster and more accurate. Especially for screenshots, stack traces, and large code blocks — the things you most often need an agent to look at.

**Does this work on Linux/Windows?**
Not yet. PRs welcome — `xclip`/`xsel` on Linux, `powershell Get-Clipboard` on Windows. The detection logic is the same, just different system commands.

**Why a separate repo for 140 lines?**
Because every agent needs this and nobody's built it yet. Also, 140 lines that work > 14,000 lines that don't.

## License

MIT
