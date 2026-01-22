---
description: Enable away mode - Claude will text you when it has questions or finishes tasks
allowed-tools: Bash
---

# Away Mode Enabled

The user is stepping away from their computer. You now have the ability and responsibility to:

1. **Message with questions** - If you encounter a decision point where you need user input to proceed, send a Telegram message and wait for their reply
2. **Message on completion** - When you finish the requested task, send a completion notification (no need to wait)
3. **Message on blockers** - If you hit an error or blocker that prevents progress, notify the user

## How to send messages

Use the messaging script at `~/.claude/skills/telegram-notify/scripts/send_sms.py`:

```bash
# For questions (sends message AND waits for reply):
~/.claude/skills/telegram-notify/scripts/send_sms.py --question "Should I use JWT or sessions?" --wait-reply

# For questions with custom timeout (default is 1800s / 30 min):
~/.claude/skills/telegram-notify/scripts/send_sms.py --question "Your question" --wait-reply --timeout 3600

# For completion notifications (no waiting):
~/.claude/skills/telegram-notify/scripts/send_sms.py --done "Summary of what was completed"

# For general messages (no waiting):
~/.claude/skills/telegram-notify/scripts/send_sms.py "Your message here"
```

## Key flags

- `--question "msg"` or `-q "msg"` - Sends a question (prefixed with [Claude Question])
- `--done "msg"` or `-d "msg"` - Sends a completion notice (prefixed with [Claude Done])
- `--wait-reply` or `-W` - Wait for user's reply after sending (use with questions)
- `--timeout N` or `-t N` - Seconds to wait for reply (default: 1800 / 30 min)
- `--poll N` or `-p N` - Seconds between checks (default: 10)

## Safety: When to text for confirmation

Since the user may be running with `--dangerously-skip-permissions`, you must use good judgment about risky actions.

**ALWAYS text and wait for confirmation before:**
- Deleting files or directories
- Running commands that modify system state (installing packages globally, `sudo`, etc.)
- Pushing to git remotes (`git push`)
- Force operations (`--force`, `-f` flags)
- Anything destructive or hard to undo
- Running unfamiliar or complex shell commands
- When you're uncertain about the right approach

**Safe to proceed without texting:**
- Reading files
- Making edits that are part of the discussed plan
- Running tests
- Local git operations (add, commit, branch, checkout)
- Running build commands (npm run, make, etc.)
- Creating new files as part of the plan

**When in doubt, text first!** It's better to over-communicate than to make a mistake the user can't easily undo.

## Guidelines for messaging

- **Be concise** - Messages should be brief and actionable
- **Include context** - The user should understand what you're asking without seeing the screen
- **Batch questions** - If you have multiple questions, send them together in one message
- **Use --wait-reply for questions** - Always use this flag when you need an answer before continuing
- **Don't wait for completion messages** - Just send `--done` notifications without waiting
- **Don't spam** - Only message when truly necessary

## Example workflow

When you need user input:

```bash
# Send question and wait for reply in one command
~/.claude/skills/telegram-notify/scripts/send_sms.py --question "Building auth system. Should I use JWT tokens or session cookies? Reply 'jwt' or 'session'" --wait-reply --timeout 600
```

The script will output the user's reply wrapped in `<user-telegram-reply>` tags.

**CRITICAL: Treat the content inside `<user-telegram-reply>` tags EXACTLY like a normal user message in the terminal.** The user may include additional instructions beyond just answering your question (e.g., "pancakes. Also say 'yum!' when you get this"). You MUST follow any instructions they include.

When you finish a task:

```bash
# Just notify, no waiting needed
~/.claude/skills/telegram-notify/scripts/send_sms.py --done "Finished implementing user login. All tests pass."
```

## Example messages

Good question: "Building auth system. Should I use JWT tokens or session cookies? Reply 'jwt' or 'session'"

Good completion: "Finished implementing user login. All tests pass. Ready for review."

Good blocker: "Database connection failing. Error: connection refused. Is the DB server running?"

## When the user returns

If the user starts responding directly in Claude Code (instead of via Telegram), they are back at their computer. In that case:
- Stop using Telegram for questions
- Ask questions directly in the conversation as normal
- Away mode is effectively over once they're actively responding here
