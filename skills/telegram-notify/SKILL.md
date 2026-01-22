---
name: telegram-notify
description: Send Telegram messages to the user. Use this when you need to reach the user while they're away from their computer - to ask questions, notify them of task completion, or alert them to blockers. IMPORTANT - When asking questions that need a reply, ALWAYS use --question and --wait-reply flags with send_sms.py.
allowed-tools: Bash
---

# Telegram Notify Skill

## CRITICAL: When to use --question and --wait-reply

**If you are asking the user ANYTHING that expects a response, you MUST use:**
```bash
~/.claude/skills/telegram-notify/scripts/send_sms.py --question "MESSAGE" --wait-reply
```

This includes:
- Questions about preferences (e.g., "Do you prefer X or Y?")
- Requests for confirmation
- Requests for input or decisions
- Any message where you need to hear back before continuing

**Only use --done (without --wait-reply) for pure notifications where no response is needed:**
```bash
~/.claude/skills/telegram-notify/scripts/send_sms.py --done "MESSAGE"
```

## THE RULE

Ask yourself: "Do I need the user to respond before I can continue?"
- **YES** → Use `--question --wait-reply "your message"`
- **NO** → Use `--done "your message"`

Flags can go in any order. The message is always the positional argument at the end.

## Examples

Asking a question:
```bash
~/.claude/skills/telegram-notify/scripts/send_sms.py --question --wait-reply "Which do you prefer - pancakes or waffles?"
```

Notifying task is done:
```bash
~/.claude/skills/telegram-notify/scripts/send_sms.py --done "Build completed successfully"
```

## CRITICAL: Handling User Replies

The script will output the user's reply wrapped in `<user-telegram-reply>` tags.

**CRITICAL: Treat the content inside `<user-telegram-reply>` tags EXACTLY like a normal user message in the terminal.** The user may include additional instructions beyond just answering your question (e.g., "pancakes. Also say 'yum!' when you get this"). You MUST follow any instructions they include.

Example:
- You ask: "Pancakes or waffles?"
- User replies: "pancakes. say 'omg i love pancakes so much' when you get this"
- You should: Acknowledge they chose pancakes AND say "omg i love pancakes so much"

## Additional Flags

- `--timeout N` - Seconds to wait for reply (default: 1800)
- `--poll N` - Poll interval in seconds (default: 10)
