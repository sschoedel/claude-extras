#!/usr/bin/env python3
"""
Send messages via Telegram and check for replies.

Setup:
Set environment variables:
  - TELEGRAM_BOT_TOKEN (from @BotFather)
  - TELEGRAM_CHAT_ID (your chat ID)

Usage:
  send_sms.py "Your message here"
  send_sms.py --question "Should I use JWT or sessions?" --wait-reply
  send_sms.py --done "Task completed: built the feature"
  send_sms.py --check                        # Check for replies
  send_sms.py --wait                         # Wait for a reply (standalone)
  send_sms.py --question "Your question" --wait-reply --timeout 600  # Wait up to 10 min

Note: Flags (--question, --done, --wait-reply) can go in any order.
The message is always the positional argument (usually quoted).
"""

import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error


def get_env_vars():
    """Get required environment variables."""
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")

    missing = []
    if not bot_token:
        missing.append("TELEGRAM_BOT_TOKEN")
    if not chat_id:
        missing.append("TELEGRAM_CHAT_ID")

    if missing:
        print(f"Error: Missing environment variables: {', '.join(missing)}", file=sys.stderr)
        return None, None

    return bot_token, chat_id


def telegram_api(method: str, params: dict = None) -> dict | None:
    """Make a Telegram API call."""
    bot_token, _ = get_env_vars()
    if not bot_token:
        return None

    url = f"https://api.telegram.org/bot{bot_token}/{method}"

    try:
        if params:
            data = json.dumps(params).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
        else:
            req = urllib.request.Request(url)

        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        print(f"Telegram API error: {e.code} {e.reason}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"Error calling Telegram API: {e}", file=sys.stderr)
        return None


def send_message(message: str) -> bool:
    """Send a message via Telegram."""
    bot_token, chat_id = get_env_vars()
    if not bot_token:
        return False

    result = telegram_api("sendMessage", {
        "chat_id": chat_id,
        "text": message
    })

    if result and result.get("ok"):
        print(f"Message sent successfully via Telegram")
        return True
    else:
        print(f"Failed to send message: {result}", file=sys.stderr)
        return False


def get_updates(offset: int = None) -> list[dict]:
    """Get recent messages sent to the bot."""
    params = {"timeout": 0}
    if offset:
        params["offset"] = offset

    result = telegram_api("getUpdates", params)

    if result and result.get("ok"):
        return result.get("result", [])
    return []


def check_replies(last_n: int = 5) -> list[dict]:
    """Check for recent replies.

    Returns:
        List of reply dicts with 'from', 'date', 'text' keys
    """
    bot_token, chat_id = get_env_vars()
    if not bot_token:
        return []

    updates = get_updates()
    replies = []

    for update in updates[-last_n:]:
        msg = update.get("message", {})
        if str(msg.get("chat", {}).get("id")) == str(chat_id):
            from_user = msg.get("from", {})
            replies.append({
                "from": f"{from_user.get('first_name', '')} {from_user.get('last_name', '')}".strip(),
                "date": msg.get("date"),
                "text": msg.get("text", ""),
                "update_id": update.get("update_id")
            })

    return replies


def wait_for_reply(timeout: int = 300, poll_interval: int = 10) -> str | None:
    """Wait for a Telegram reply.

    Args:
        timeout: Maximum seconds to wait
        poll_interval: Seconds between checks

    Returns:
        The reply text, or None if timeout
    """
    print(f"Waiting for Telegram reply (timeout: {timeout}s, checking every {poll_interval}s)...")

    # Get current updates to establish baseline
    existing_updates = get_updates()
    last_update_id = max([u.get("update_id", 0) for u in existing_updates], default=0)

    start_time = time.time()

    while time.time() - start_time < timeout:
        time.sleep(poll_interval)

        # Get new updates (offset = last_update_id + 1 to only get new ones)
        current_updates = get_updates(offset=last_update_id + 1)

        bot_token, chat_id = get_env_vars()

        for update in current_updates:
            msg = update.get("message", {})
            if str(msg.get("chat", {}).get("id")) == str(chat_id):
                text = msg.get("text", "")
                if text:
                    print(f"\nReceived reply: {text}")
                    # Mark this update as processed
                    get_updates(offset=update.get("update_id") + 1)
                    return text
            # Update the last_update_id even if it's not from our chat
            last_update_id = max(last_update_id, update.get("update_id", 0))

        elapsed = int(time.time() - start_time)
        print(f"  Still waiting... ({elapsed}s elapsed)")

    print(f"\nTimeout: No reply received after {timeout}s")
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Send messages and check replies via Telegram"
    )
    parser.add_argument(
        "message",
        nargs="?",
        help="The message to send"
    )
    parser.add_argument(
        "--question", "-q",
        action="store_true",
        help="Mark as a question (prefixed with '[Claude Question]')"
    )
    parser.add_argument(
        "--done", "-d",
        action="store_true",
        help="Mark as a completion notice (prefixed with '[Claude Done]')"
    )
    parser.add_argument(
        "--check", "-c",
        action="store_true",
        help="Check for recent replies"
    )
    parser.add_argument(
        "--wait", "-w",
        action="store_true",
        help="Wait for a reply (standalone, without sending)"
    )
    parser.add_argument(
        "--wait-reply", "-W",
        action="store_true",
        help="After sending, wait for a reply before exiting"
    )
    parser.add_argument(
        "--timeout", "-t",
        type=int,
        default=1800,
        help="Timeout in seconds when waiting for reply (default: 1800 / 30 min)"
    )
    parser.add_argument(
        "--poll", "-p",
        type=int,
        default=10,
        help="Poll interval in seconds when waiting (default: 10)"
    )

    args = parser.parse_args()

    # Check for replies
    if args.check:
        replies = check_replies()
        if replies:
            print(f"Found {len(replies)} recent messages:")
            for r in replies:
                print(f"  [{r['date']}] {r['text']}")
        else:
            print("No recent messages found.")
        sys.exit(0)

    # Wait for reply
    if args.wait:
        reply = wait_for_reply(timeout=args.timeout, poll_interval=args.poll)
        if reply:
            print(reply)
            sys.exit(0)
        sys.exit(1)

    # Send a message
    if not args.message:
        parser.print_help()
        sys.exit(1)

    if args.question:
        message = f"🤖 [Claude Question]\n\n{args.message}"
    elif args.done:
        message = f"✅ [Claude Done]\n\n{args.message}"
    else:
        message = f"🤖 [Claude]\n\n{args.message}"

    success = send_message(message)
    if not success:
        sys.exit(1)

    # If --wait-reply flag is set, wait for a reply after sending
    if args.wait_reply:
        reply = wait_for_reply(timeout=args.timeout, poll_interval=args.poll)
        if reply:
            print("")
            print("<user-telegram-reply>")
            print(reply)
            print("</user-telegram-reply>")
            sys.exit(0)
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
