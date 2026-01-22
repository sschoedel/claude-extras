# claude-extras

Custom commands and skills for [Claude Code](https://claude.ai/claude-code).

## What's Included

### Commands

- **`/away`** - Enable away mode. Claude will send you Telegram messages using the telegram-notify skill when it has questions or finishes tasks, allowing you to step away from your computer while Claude works.

### Skills

- **`telegram-notify`** - Send Telegram messages to the user. Enables Claude to reach you while you're away from your computer for questions, task completion notifications, or alerts about blockers.

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/sschoedel/claude-extras.git
   cd claude-extras
   ```

2. Run the install script:
   ```bash
   ./install.sh
   ```

   This creates symlinks in `~/.claude/commands/` and `~/.claude/skills/` pointing to this repo.

3. Set up Telegram (required for telegram-notify skill):

   a. Create a Telegram bot via [@BotFather](https://t.me/BotFather) and get your bot token

   b. Start a chat with your bot and send any message

   c. Get your chat ID by visiting: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`

   d. Add these environment variables to your shell profile (e.g., `~/.bashrc` or `~/.zshrc`):
   ```bash
   export TELEGRAM_BOT_TOKEN="your_bot_token_here"
   export TELEGRAM_CHAT_ID="your_chat_id_here"
   ```

## Uninstallation

```bash
./uninstall.sh
```

This removes the symlinks from `~/.claude/` but leaves the repo intact.

## Usage

### Away Mode

When you need to step away from your computer but want Claude to continue working:

1. Give Claude a task
2. Type `/away` to enable away mode
3. Claude will text you via Telegram when:
   - It has a question that needs your input
   - It finishes the task
   - It hits a blocker

### Direct Telegram Notifications

You can also use the telegram-notify skill directly in your prompts to have Claude send you notifications.

## Requirements

- Python 3.10+ (uses only standard library, no pip packages needed)
- Claude Code CLI
- Telegram account and bot
