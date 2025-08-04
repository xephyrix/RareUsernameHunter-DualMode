import os
import requests
import concurrent.futures
import time
import re
import unicodedata
import random
import itertools

# -------------------------
# Global Settings
# -------------------------
MAX_LENGTH = 22
THREADS = 20  # Fast scans
SAVE_DIR = os.path.join(os.path.expanduser("~"), "Desktop")
RARE_LETTERS = set("jqxzv")

# -------------------------
# Word Sources for Deep Scan
# -------------------------
WORD_SOURCES = [
    "https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt",
    "https://raw.githubusercontent.com/epidemian/fantasy-name-database/master/fantasy_names.txt",
    "https://raw.githubusercontent.com/taivop/joke-dataset/master/other/norse_myth_words.txt",
    "https://raw.githubusercontent.com/napsternxg/pantheon-dataset/master/greek_mythology.txt",
    "https://raw.githubusercontent.com/Kyubyong/wordlists/master/japanese_romaji.txt"
]

# -------------------------
# Premium short lists for speed modes
# -------------------------
SHORT_4_5 = [
    "aura", "odin", "loki", "ryuu", "zeus", "myth", "nova", "vexi", "kael", "zyra",
    "zorn", "rune", "finn", "aero", "lyra", "xane", "zane", "noir", "blaz", "drak",
    "alfa", "orix", "vorn", "kris", "nero", "yxen", "fynn", "tarn", "mira",
    "aric", "cyra", "azra", "nyra", "kaia", "raen", "thyr", "nyan", "skye", "vlad"
]
SHORT_5_6 = [
    "valor", "myth", "lumin", "zephyr", "nova", "eclip", "ember", "aegis",
    "phoenix", "vortex", "auror", "griff", "cinde", "nexus", "forti", "storm",
    "blaze", "flame", "wolf", "hawk", "kami", "ryuu", "odin", "loki", "freya",
    "tsuki", "aura", "forge", "realm", "draco", "zoran", "kaine", "strix", "nyxor",
    "alric", "cyren", "torin", "lyric", "xeric", "azura", "fenix", "myric", "eiron",
    "tovin", "astri", "orion", "kairo", "celis", "arion"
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

# -------------------------
# Name Generators
# -------------------------
def generate_names(base_words, min_len=3, max_len=MAX_LENGTH, combos=True):
    names = set()
    for w in base_words:
        if min_len <= len(w) <= max_len:
            names.add(w)
    if combos:
        for a, b in itertools.product(base_words, repeat=2):
            name = a + b
            if len(name) <= max_len:
                names.add(name)
    return sorted(names)

def generate_short_blends(word_list, min_len, max_len):
    names = set()
    for w in word_list:
        if min_len <= len(w) <= max_len:
            names.add(w)
    for _ in range(500):
        w1, w2 = random.choice(word_list), random.choice(word_list)
        combo = (w1[:3] + w2[:3])[:max_len]
        if min_len <= len(combo) <= max_len:
            names.add(combo)
    return sorted(names)

def generate_random_humanish(count=5000, min_len=4, max_len=8):
    vowels = "aeiou"
    consonants = "bcdfghjklmnpqrstvwxyz"
    names = set()
    while len(names) < count:
        length = random.randint(min_len, max_len)
        # Alternate consonant/vowel for pronounceability
        word = ""
        use_consonant = random.choice([True, False])
        for _ in range(length):
            if use_consonant:
                word += random.choice(consonants)
            else:
                word += random.choice(vowels)
            use_consonant = not use_consonant
        names.add(word)
    return sorted(names)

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
# Save Utility
# -------------------------
def save_available(save_file, available):
    with open(save_file, "a") as f:
        for name in available:
            f.write(name + "\n")

# -------------------------
# Main
# -------------------------
if __name__ == "__main__":
    print("\n🔍 All‑in‑One Rare Username Hunter\n")
    print("1️⃣ Lite Quick Scan (4–22 letters)")
    print("2️⃣ Deep Overnight Scan (global rare)")
    print("3️⃣ Fast Short Scan – 4–5 letters")
    print("4️⃣ Fast Short Scan – 5–6 letters")
    print("5️⃣ Pure Random Human‑ish Mode (4–8 letters)")
    choice = input("\nEnter choice (1-5): ").strip()

    if choice == "1":
        base_words = SHORT_5_6 + SHORT_4_5
        names = generate_names(base_words, 4, 22, combos=False)
        save_file = os.path.join(SAVE_DIR, "lite_scan.txt")
    elif choice == "2":
        base_words = []
        for src in WORD_SOURCES:
            base_words.extend(fetch_wordlist(src))
        names = generate_names(base_words, 3, 22, combos=True)
        save_file = os.path.join(SAVE_DIR, "deep_scan.txt")
    elif choice == "3":
        names = generate_short_blends(SHORT_4_5, 4, 5)
        save_file = os.path.join(SAVE_DIR, "short_4_5.txt")
    elif choice == "4":
        names = generate_short_blends(SHORT_5_6, 5, 6)
        save_file = os.path.join(SAVE_DIR, "short_5_6.txt")
    elif choice == "5":
        names = generate_random_humanish(5000, 4, 8)
        save_file = os.path.join(SAVE_DIR, "random_humanish.txt")
    else:
        print("❌ Invalid choice")
        exit()

    print(f"\n✅ Generated {len(names)} candidates.")
    available = []
    start = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=THREADS) as executor:
        for uname, status in executor.map(check_username, names):
            print(f"@{uname} → {status}")
            if status == "available":
                available.append(uname)

    save_available(save_file, available)

    print(f"\n✅ Done in {time.time() - start:.2f} seconds.")
    print(f"💾 Found {len(available)} available names. Saved in: {save_file}")