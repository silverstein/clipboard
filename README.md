# clipboard

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Paste into any AI agent.** Copy text, a screenshot, or a file in Finder — then tell your agent `/paste` and it sees what you see.

Agents can't press `Cmd-V`. This skill reads the macOS pasteboard directly and injects the content into the conversation — text as text, images as images, file paths as paths. One command, zero config.

```
you:   /paste fix this
agent: [reads clipboard → sees your error screenshot → explains the fix]
```

### Works with

<p align="center">
  <a href="#claude-code">Claude Code</a> &bull;
  <a href="#codex">Codex</a> &bull;
  <a href="#any-agent">Any agent that runs shell commands</a>
</p>

## Install

### Claude Code

Copy the slash command into your global commands:

```bash
mkdir -p ~/.claude/commands
curl -fsSL https://raw.githubusercontent.com/silverstein/clipboard/main/.claude/commands/paste.md \
  -o ~/.claude/commands/paste.md
```

Then in any Claude Code session:

```
/paste                    # Show clipboard contents
/paste fix this           # Paste + act on it
/paste explain            # Paste + explain what it is
/paste turn into bullets  # Paste + transform
```

### Codex

Copy the skill into your agents directory:

```bash
mkdir -p ~/.agents/skills/clipboard/scripts
curl -fsSL https://raw.githubusercontent.com/silverstein/clipboard/main/clipboard.py \
  -o ~/.agents/skills/clipboard/scripts/clipboard.py
curl -fsSL https://raw.githubusercontent.com/silverstein/clipboard/main/SKILL.md \
  -o ~/.agents/skills/clipboard/SKILL.md
curl -fsSL https://raw.githubusercontent.com/silverstein/clipboard/main/openai.yaml \
  -o ~/.agents/skills/clipboard/agents/openai.yaml
chmod +x ~/.agents/skills/clipboard/scripts/clipboard.py
```

### Any agent

The core is a single Python script. Run it from any agent that can execute shell commands:

```bash
# Detect what's on the clipboard
python3 clipboard.py latest --json

# Get raw text
python3 clipboard.py latest

# Export clipboard image
python3 clipboard.py save-image --output /tmp/clipboard.png
```

## What it handles

| Clipboard content | What the agent gets |
|---|---|
| **Text** (code, URLs, errors, JSON) | Raw text, formatted appropriately |
| **Screenshot / image** | Exported PNG, viewed by the agent visually |
| **Finder file copy** | File path + metadata (`is_directory`) |
| **Empty** | "Clipboard is empty" |

Detection priority: text → image → file → empty. This matches real-world frequency — you paste text 90% of the time.

## Requirements

- **macOS** (uses `pbpaste`, `osascript`)
- **Python 3** (ships with macOS)
- **pngpaste** (for image support): `brew install pngpaste`

## How it works

```
Cmd-C (you) → clipboard.py reads pasteboard → agent sees the content
                  │
                  ├── text?  → pbpaste → raw text
                  ├── image? → pngpaste → /tmp/clipboard.png → agent views it
                  ├── file?  → osascript "clipboard as alias" → POSIX path
                  └── empty? → say so
```

No clipboard history, no daemon, no polling. Reads the current pasteboard item once and returns it. Your clipboard manager (Raycast, Alfred, etc.) handles history — this handles the bridge to your agent.

## The script

`clipboard.py` is ~140 lines with zero dependencies beyond the standard library. It uses:

- `osascript -e 'clipboard info'` to detect content type
- `pbpaste` for text
- `pngpaste` for image export
- `osascript ... 'the clipboard as alias'` for Finder file copies

## License

MIT
