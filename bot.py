# Another Family - Instagram GC Welcome Bot (Python)
# Py system, config file diye chalabe.
#
# config.txt format - prottek line e ekta kore:
#   Line 1: bot er username  (jei ID te bot boshabe)
#   Line 2: oi ID er password
#   Line 3: owner er username (jake bot ta dibe / GC er owner)
#   Line 4: GC er nam (optional, default: Another Family)
#
# Example config.txt:
#   my_bot_account
#   my_bot_password
#   mahir_username
#   Another Family
#
# SAFETY:
# - Main personal account diye bot chalabe na, alada ekta bot account use koro.
# - Password kokhono chat e / GitHub e dibe na.
#   Local e config.txt e bosabe, Render e Environment Variables e bosabe.
# - Instagram unofficial login use kore, tai majhe majhe login challenge /
#   2FA chaite pare, ar account risk thake. Eta jene use koro.

import os
import json
import time
import threading
from pathlib import Path

from instagrapi import Client
from instagrapi.exceptions import TwoFactorRequired, ChallengeRequired, LoginRequired

BASE_DIR = Path(__file__).parent
CONFIG_FILE = BASE_DIR / "config.txt"
SEEN_FILE = BASE_DIR / "seen.json"
SESSION_FILE = BASE_DIR / "session.json"

GC_NAME = "Another Family"
CHECK_EVERY_SECONDS = 60  # 60 sec por por GC check korbe

WELCOME_TEMPLATE = (
    "𓆩♡𓆪 welcome to Another Family, @{username} 𓆩♡𓆪\n"
    "new member, new vibe ✨\n"
    "stay chill, stay sweet, this family is yours now 🤍"
)


def load_config():
    """Config.txt theke poro, na thakle Render env theke nao."""
    bot_user = os.getenv("BOT_USERNAME", "").strip()
    bot_pass = os.getenv("BOT_PASSWORD", "").strip()
    owner = os.getenv("OWNER_USERNAME", "").strip()
    gc_name = os.getenv("GC_NAME", "").strip() or GC_NAME

    if CONFIG_FILE.exists():
        lines = [l.strip() for l in CONFIG_FILE.read_text(encoding="utf-8").splitlines()]
        # Khali line bad dao
        lines = [l for l in lines if l]
        if len(lines) >= 1 and not bot_user:
            bot_user = lines[0]
        if len(lines) >= 2 and not bot_pass:
            bot_pass = lines[1]
        if len(lines) >= 3 and not owner:
            owner = lines[2]
        if len(lines) >= 4 and not os.getenv("GC_NAME"):
            gc_name = lines[3]

    if not bot_user or not bot_pass:
        print("BOT_USERNAME / BOT_PASSWORD pai nai. Render Environment e bosao, tarpor redeploy dao.")
        return None, None, owner, gc_name
    return bot_user, bot_pass, owner, gc_name


def load_seen():
    if SEEN_FILE.exists():
        try:
            return set(json.loads(SEEN_FILE.read_text(encoding="utf-8")))
        except Exception:
            return set()
    return set()


def save_seen(seen):
    SEEN_FILE.write_text(json.dumps(sorted(seen)), encoding="utf-8")


def login_client(bot_user, bot_pass):
    cl = Client()
    # Age session thakle seta diye login, bar bar password lagbe na
    if SESSION_FILE.exists():
        try:
            cl.load_settings(SESSION_FILE)
            cl.login(bot_user, bot_pass)
            print("Session diye login hoyeche.")
            return cl
        except Exception as e:
            print(f"Old session kaj korlo na: {e}")

    try:
        cl.login(bot_user, bot_pass)
    except TwoFactorRequired:
        print("2FA lagbe. Terminal e code dao.")
        code = input("2FA code: ").strip()
        cl.two_factor_login(code)
    except ChallengeRequired:
        print("Instagram challenge diyeche. Instagram app e giye approve koro, tarpor abar chalao.")
        raise
    except LoginRequired:
        print("Login holo na. Username / password check koro.")
        raise

    cl.dump_settings(SESSION_FILE)
    print(f"Login hoyeche: @{bot_user}")
    return cl


def find_gc_thread(cl, gc_name):
    """Another Family GC ta khujo."""
    threads = cl.direct_threads(amount=30)
    for t in threads:
        title = (t.title or "").strip()
        if title.lower() == gc_name.lower():
            return t
    # Title na mille, thread er nam e GC nam ache kina dekho
    for t in threads:
        title = (t.title or "").lower()
        if gc_name.lower() in title:
            return t
    return None


def bot_loop():
    while True:
        bot_user, bot_pass, owner, gc_name = load_config()
        if not bot_user or not bot_pass:
            print("Waiting for BOT_USERNAME / BOT_PASSWORD... 60 sec por abar check korbe.")
            time.sleep(60)
            continue
        break

    print(f"Bot: @{bot_user} | Owner: @{owner} | GC: {gc_name}")

    try:
        cl = login_client(bot_user, bot_pass)
    except Exception as e:
        print(f"Login holo na: {e}. Instagram app e challenge / 2FA check koro, 60 sec por abar try korbe.")
        time.sleep(60)
        return bot_loop()

    seen = load_seen()
    first_run = len(seen) == 0

    while True:
        try:
            thread = find_gc_thread(cl, gc_name)
            if not thread:
                print(f"GC '{gc_name}' pelam na. Bot ke GC te add koro, tarpor abar try korbe.")
                time.sleep(CHECK_EVERY_SECONDS)
                continue

            # Thread er bortoman member ra
            current_ids = set()
            for u in thread.users:
                current_ids.add(str(u.pk))

            # Prothom bar sudhu member list save koro, sobai ke welcome dibe na
            if first_run:
                seen = current_ids
                save_seen(seen)
                first_run = False
                print(f"GC pelam: {gc_name} | Member: {len(seen)} jon")
                time.sleep(CHECK_EVERY_SECONDS)
                continue

            new_ids = current_ids - seen
            for uid in new_ids:
                try:
                    info = cl.user_info(int(uid))
                    username = info.username
                except Exception:
                    username = uid

                # Owner ke welcome dibe na
                if owner and username.lower() == owner.lower():
                    seen.add(uid)
                    save_seen(seen)
                    continue

                msg = WELCOME_TEMPLATE.format(username=username)
                cl.direct_send(msg, thread_ids=[thread.id])
                print(f"Welcome dilam: @{username}")
                seen.add(uid)
                save_seen(seen)
                time.sleep(3)  # spam na hoy, ektu gap

            time.sleep(CHECK_EVERY_SECONDS)

        except LoginRequired:
            print("Login expire hoyeche, abar login korchi...")
            cl = login_client(bot_user, bot_pass)
            time.sleep(10)
        except Exception as e:
            print(f"Error: {e}. {CHECK_EVERY_SECONDS} sec por abar try korbe.")
            time.sleep(CHECK_EVERY_SECONDS)


# Render Web Service beche thakar jonno ekta choto health server
# Bot ta background thread e cholbe, web ta port e cholbe
def start_health_server():
    from http.server import BaseHTTPRequestHandler, HTTPServer
    port = int(os.getenv("PORT", "10000"))

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Another Family bot is running")
        def log_message(self, *args):
            pass

    HTTPServer(("0.0.0.0", port), H).serve_forever()


if __name__ == "__main__":
    threading.Thread(target=start_health_server, daemon=True).start()
    bot_loop()
