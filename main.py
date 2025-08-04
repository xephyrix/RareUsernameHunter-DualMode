import os
import random
import requests
import itertools
import time
import concurrent.futures
import re
import unicodedata

# -------------------------
# SETTINGS
# -------------------------
MAX_LENGTH = 22
SAVE_FILE = os.path.join(os.path.expanduser("~"), "Desktop", "rare_mythic_usernames.txt")
CHECKED_FILE = os.path.join(os.path.expanduser("~"), "Desktop", "checked_names.txt")
RARE_LETTERS = set("jqxzv")

# Word sources for deep mode
WORD_SOURCES = [
    "https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt",
    "https://raw.githubusercontent.com/epidemian/fantasy-name-database/master/fantasy_names.txt",
    "https://raw.githubusercontent.com/taivop/joke-dataset/master/other/norse_myth_words.txt",
    "https://raw.githubusercontent.com/napsternxg/pantheon-dataset/master/greek_mythology.txt",
    "https://raw.githubusercontent.com/Kyubyong/wordlists/master/japanese_romaji.txt"
]

# -------------------------
# Utilities
# -------------------------
def transliterate_to_english(word):
    nfkd_form = unicodedata.normalize('NFKD', word)
    ascii_word = "".join([c for c in nfkd_form if ord(c) < 128])
    return re.sub(r'[^a-zA-Z]', '', ascii_word).lower()

def fetch_wordlist(url):
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        raw_words = [w.strip() for w in r.text.split("\n") if w.strip()]
        clean_words = [transliterate_to_english(w) for w in raw_words]
        return [w for w in clean_words if w.isalpha()]
    except:
        return []

def load_all_words(deep_mode=True):
    if deep_mode:
        print("📥 Downloading full rare & mythic word lists...")
        all_words = set()
        for src in WORD_SOURCES:
            words = fetch_wordlist(src)
            all_words.update(words)
            print(f"  ⤷ Loaded {len(words)} from {src}")
        return list(all_words)
    else:
        # Small, quick list for lite mode
        return [
            "valor", "mythic", "arcane", "lumin", "zephyr", "nova", "eclipse", "ember",
            "phoenix", "vortex", "aurora", "dragon", "griffin", "cinder", "spirit",
            "nexus", "fortis", "storm", "blaze", "shadow", "flame", "wolf", "hawk",
            "kami", "ryu", "odin", "loki", "freya", "tsuki", "aura", "forge", "realm"
        ]

# -------------------------
# Rarity Scoring
# -------------------------
def score_name(name):
    score = sum(3 for c in name if c in RARE_LETTERS)
    mythic_bonus = ["dragon", "nova", "valor", "myth", "aura", "phoenix", "shadow", "spirit", "forge", "realm", "odin", "zeus", "kami", "ryu", "tsuki", "loki"]
    if any(term in name for term in mythic_bonus):
        score += 4
    if 8 <= len(name) <= 14:
        score += 1
    return score

# -------------------------
# Name Generation
# -------------------------
def generate_names(base_words, deep_mode=True):
    generated = set()

    for w in base_words:
        if 3 <= len(w) <= MAX_LENGTH:
            generated.add(w)

    if deep_mode:
        for a, b in itertools.product(base_words, repeat=2):
            name = a + b
            if len(name) <= MAX_LENGTH:
                generated.add(name)

        short_words = [w for w in base_words if len(w) <= 6]
        for a, b, c in itertools.product(short_words, repeat=3):
            name = a + b + c
            if len(name) <= MAX_LENGTH:
                generated.add(name)

    return sorted(generated, key=lambda n: -score_name(n))

# -------------------------
# Availability Check
# -------------------------
def check_username(username):
    url = f"https://fragment.com/api/v1/users/{username}"
    try:
        r = requests.get(url, timeout=5)
        if r.status_code == 404:
            return username, "available"
        elif r.status_code == 200:
            try:
                data = r.json()
                if "auction" in data.get("status", "").lower():
                    return username, "auction"
                else:
                    return username, "taken"
            except:
                return username, "taken"
        else:
            return username, "error"
    except:
        return username, "error"

# -------------------------
# Main
# -------------------------
if __name__ == "__main__":
    print("Select mode:")
    print("1️⃣ Lite Mode (Quick daytime scan)")
    print("2️⃣ Deep Mode (Overnight global rare search)")
    choice = input("Enter 1 or 2: ").strip()

    if choice == "1":
        deep_mode = False
        THREADS = 20
        BATCH_SIZE = 200
        PAUSE_TIME = 5
    else:
        deep_mode = True
        THREADS = 12
        BATCH_SIZE = 40
        PAUSE_TIME = 25

    base_words = load_all_words(deep_mode)
    print(f"✅ Total base words: {len(base_words)}")

    print("🔮 Generating usernames...")
    all_names = generate_names(base_words, deep_mode)
    print(f"✅ Generated {len(all_names)} candidates.")

    # Resume support
    checked = set()
    if os.path.exists(CHECKED_FILE):
        with open(CHECKED_FILE, "r") as f:
            checked = set(line.strip() for line in f)
        print(f"♻️ Resuming — already checked {len(checked)} names.")

    available = []
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as f:
            available = [line.strip() for line in f]

    to_check = [n for n in all_names if n not in checked]
    print(f"🕵️ Will check {len(to_check)} new usernames.")

    for i in range(0, len(to_check), BATCH_SIZE):
        batch = to_check[i:i + BATCH_SIZE]
        print(f"\n🚀 Checking batch {i // BATCH_SIZE + 1} ({len(batch)} names)...")

        with concurrent.futures.ThreadPoolExecutor(max_workers=THREADS) as executor:
            for uname, status in executor.map(check_username, batch):
                print(f"@{uname} → {status}")
                checked.add(uname)
                if status == "available":
                    available.append(uname)
                    with open(SAVE_FILE, "a") as f:
                        f.write(uname + "\n")

        with open(CHECKED_FILE, "w") as f:
            for name in checked:
                f.write(name + "\n")

        print(f"⏳ Sleeping {PAUSE_TIME} seconds...")
        time.sleep(PAUSE_TIME)

    print(f"\n✅ Done! Found {len(available)} available usernames.")
    print(f"💾 Available saved in: {SAVE_FILE}")