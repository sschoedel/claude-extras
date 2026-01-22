#!/bin/bash
#
# Creates symlinks from ~/.claude/commands and ~/.claude/skills to this repo
#

set -e

# Get the directory where this script lives
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing additional claude capabilities from: $SCRIPT_DIR"
echo ""

# Create ~/.claude directories if they don't exist
mkdir -p ~/.claude/commands
mkdir -p ~/.claude/skills

# Track what we install
INSTALLED_COMMANDS=()
INSTALLED_SKILLS=()

# Install commands (symlink each .md file)
if [ -d "$SCRIPT_DIR/commands" ]; then
    for cmd in "$SCRIPT_DIR/commands"/*.md; do
        if [ -f "$cmd" ]; then
            name=$(basename "$cmd")
            target="$HOME/.claude/commands/$name"

            # Remove existing symlink or file if present
            if [ -L "$target" ] || [ -f "$target" ]; then
                rm "$target"
            fi

            ln -s "$cmd" "$target"
            INSTALLED_COMMANDS+=("$name")
        fi
    done
fi

# Install skills (symlink each skill directory)
if [ -d "$SCRIPT_DIR/skills" ]; then
    for skill_dir in "$SCRIPT_DIR/skills"/*/; do
        if [ -d "$skill_dir" ]; then
            name=$(basename "$skill_dir")
            target="$HOME/.claude/skills/$name"

            # Remove existing symlink or directory if present
            if [ -L "$target" ]; then
                rm "$target"
            elif [ -d "$target" ]; then
                echo "Warning: $target exists as a directory. Skipping (remove manually if you want to replace it)."
                continue
            fi

            ln -s "${skill_dir%/}" "$target"
            INSTALLED_SKILLS+=("$name")
        fi
    done
fi

echo "Installation complete!"
echo ""

if [ ${#INSTALLED_COMMANDS[@]} -gt 0 ]; then
    echo "Commands installed:"
    for cmd in "${INSTALLED_COMMANDS[@]}"; do
        echo "  - /${cmd%.md}"
    done
    echo ""
fi

if [ ${#INSTALLED_SKILLS[@]} -gt 0 ]; then
    echo "Skills installed:"
    for skill in "${INSTALLED_SKILLS[@]}"; do
        echo "  - $skill"
    done
    echo ""
fi

# Check for required environment variables for telegram-notify
if [[ " ${INSTALLED_SKILLS[*]} " =~ " telegram-notify " ]]; then
    echo "---"
    echo "telegram-notify setup:"
    echo ""
    if [ -z "$TELEGRAM_BOT_TOKEN" ]; then
        echo "  WARNING: TELEGRAM_BOT_TOKEN is not set"
        echo "  Get a token from @BotFather on Telegram"
    else
        echo "  TELEGRAM_BOT_TOKEN: set"
    fi
    if [ -z "$TELEGRAM_CHAT_ID" ]; then
        echo "  WARNING: TELEGRAM_CHAT_ID is not set"
        echo "  Send a message to your bot, then visit:"
        echo "  https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates"
        echo "  to find your chat ID"
    else
        echo "  TELEGRAM_CHAT_ID: set"
    fi
    echo ""
fi
