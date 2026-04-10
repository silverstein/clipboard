# /paste - Clipboard Paste

Read the current macOS clipboard through the shared clipboard helper and use it immediately in this conversation.

If `$ARGUMENTS` is non-empty, treat it as the instruction for what to do with the pasted content after reading it. Examples: `/paste explain this`, `/paste summarize`, `/paste turn this into bullets`.

## Steps

1. Detect the clipboard item:
   ```bash
   python3 ~/.agents/skills/clipboard/scripts/clipboard.py latest --json
   ```
2. If `kind` is `text`:
   - Use the `text` value as the pasted content.
   - If `$ARGUMENTS` is empty, show the content immediately with no preamble.
   - If `$ARGUMENTS` is non-empty, apply that instruction to the pasted text instead of echoing it back first.
   - Preserve it exactly unless light formatting clearly improves readability.
   - For code, JSON, config, logs, or stack traces, prefer fenced code blocks.
   - If the surrounding intent is obvious from context, continue acting on that content after pulling it in.
3. If `kind` is `image`:
   - Export it:
     ```bash
     python3 ~/.agents/skills/clipboard/scripts/clipboard.py save-image --output /tmp/claude-clipboard-paste.png
     ```
   - Use the Read tool on `/tmp/claude-clipboard-paste.png` to view the image visually.
   - If `$ARGUMENTS` is non-empty, apply that instruction to the image after viewing it.
   - Otherwise describe what you see and continue from there.
4. If `kind` is `file`:
   - Treat the returned path as the pasted item.
   - If `$ARGUMENTS` is empty, show the path immediately with no preamble.
   - If `$ARGUMENTS` is non-empty, use the file at that path as the primary input and follow the instruction.
5. If `kind` is `empty`, say so briefly.

## Rules

- Do not simulate `Cmd-V`; read the pasteboard directly.
- Do not read the clipboard multiple times unless the first read fails.
- Keep the behavior paste-like: immediate and minimal.
