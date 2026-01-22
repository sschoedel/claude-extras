#!/bin/bash
#
# Removes symlinks created by install.sh
#

set -e

# Get the directory where this script lives
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Uninstalling claude-extras..."
echo ""

REMOVED_COMMANDS=()
REMOVED_SKILLS=()

# Remove command symlinks
if [ -d "$SCRIPT_DIR/commands" ]; then
    for cmd in "$SCRIPT_DIR/commands"/*.md; do
        if [ -f "$cmd" ]; then
            name=$(basename "$cmd")
            target="$HOME/.claude/commands/$name"

            if [ -L "$target" ]; then
                # Verify it points to our file before removing
                link_target=$(readlink "$target")
                if [ "$link_target" = "$cmd" ]; then
                    rm "$target"
                    REMOVED_COMMANDS+=("$name")
                fi
            fi
        fi
    done
fi

# Remove skill symlinks
if [ -d "$SCRIPT_DIR/skills" ]; then
    for skill_dir in "$SCRIPT_DIR/skills"/*/; do
        if [ -d "$skill_dir" ]; then
            name=$(basename "$skill_dir")
            target="$HOME/.claude/skills/$name"

            if [ -L "$target" ]; then
                # Verify it points to our directory before removing
                link_target=$(readlink "$target")
                if [ "$link_target" = "${skill_dir%/}" ]; then
                    rm "$target"
                    REMOVED_SKILLS+=("$name")
                fi
            fi
        fi
    done
fi

echo "Uninstall complete!"
echo ""

if [ ${#REMOVED_COMMANDS[@]} -gt 0 ]; then
    echo "Commands removed:"
    for cmd in "${REMOVED_COMMANDS[@]}"; do
        echo "  - /${cmd%.md}"
    done
    echo ""
fi

if [ ${#REMOVED_SKILLS[@]} -gt 0 ]; then
    echo "Skills removed:"
    for skill in "${REMOVED_SKILLS[@]}"; do
        echo "  - $skill"
    done
    echo ""
fi

if [ ${#REMOVED_COMMANDS[@]} -eq 0 ] && [ ${#REMOVED_SKILLS[@]} -eq 0 ]; then
    echo "Nothing to uninstall (no symlinks found pointing to this repo)."
fi
