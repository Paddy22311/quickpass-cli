import secrets
import string
import argparse
import math
import subprocess
import sys
import json
import uuid

WORD_LIST = [
    "amber", "anchor", "atlas", "aurora", "badger", "bamboo", "beacon", "breeze",
    "canyon", "cedar", "cipher", "comet", "copper", "coral", "crimson", "crystal",
    "delta", "dragon", "eclipse", "emerald", "falcon", "flint", "forest", "fossil",
    "galaxy", "glacier", "granite", "harbor", "horizon", "indigo", "island", "jasper",
    "lantern", "marble", "meadow", "meteor", "nebula", "nectar", "obsidian", "onyx",
    "orchid", "panther", "pebble", "phoenix", "pioneer", "planet", "prism", "quartz",
    "raven", "redwood", "ripple", "saffron", "sapphire", "shadow", "silver", "solstice",
    "spark", "spruce", "summit", "tempest", "thistle", "thunder", "timber", "topaz",
    "velvet", "vertex", "voyager", "whisper", "willow", "zephyr", "zenith", "cobalt",
    "griffin", "lynx", "monarch", "nomad", "opal", "pulse", "ridge", "warden"
]

CONSONANTS = "bcdfghjklmnpqrstvwxyz"
VOWELS = "aeiou"

def generate_password(
    length=16,
    use_upper=True,
    use_lower=True,
    use_digits=True,
    use_symbols=True,
    custom_symbols="!@#$%^&*()-_=+",
    exclude_ambiguous=False
):
    pools = []
    if use_upper:
        pools.append(string.ascii_uppercase)
    if use_lower:
        pools.append(string.ascii_lowercase)
    if use_digits:
        pools.append(string.digits)
    if use_symbols and custom_symbols:
        pools.append(custom_symbols)

    if not pools:
        raise ValueError("At least one character type must be enabled.")

    if exclude_ambiguous:
        pools = ["".join(c for c in p if c not in "0O1lI") for p in pools]
        pools = [p for p in pools if p]

    all_chars = "".join(pools)
    if length >= len(pools):
        password_chars = [secrets.choice(p) for p in pools]
        password_chars += [secrets.choice(all_chars) for _ in range(length - len(pools))]
        secrets.SystemRandom().shuffle(password_chars)
        return "".join(password_chars)

    return "".join(secrets.choice(all_chars) for _ in range(length))

def generate_passphrase(words=4, separator="-", capitalize=False, add_number=False):
    chosen = [secrets.choice(WORD_LIST) for _ in range(words)]
    if capitalize:
        chosen = [w.capitalize() for w in chosen]
    if add_number and chosen:
        idx = secrets.randbelow(len(chosen))
        chosen[idx] = f"{chosen[idx]}{secrets.randbelow(10)}"
    return separator.join(chosen)

def generate_pronounceable(length=12):
    chars = []
    for i in range(length):
        pool = CONSONANTS if i % 2 == 0 else VOWELS
        ch = secrets.choice(pool)
        if i == 0:
            ch = ch.upper()
        chars.append(ch)
    return "".join(chars)

def generate_pin(length=6):
    return "".join(secrets.choice(string.digits) for _ in range(length))

def generate_hex_token(bytes_length=16):
    return secrets.token_hex(bytes_length)

def generate_uuid_token():
    return str(uuid.uuid4())

def estimate_crack_time(entropy_bits):
    guesses_per_sec = 10_000_000_000  # 10 billion guesses/sec (modern GPU rig)
    seconds = (2 ** entropy_bits) / guesses_per_sec
    if seconds < 1:
        return "Instant"
    if seconds < 60:
        return f"{int(seconds)} seconds"
    if seconds < 3600:
        return f"{int(seconds // 60)} minutes"
    if seconds < 86400:
        return f"{int(seconds // 3600)} hours"
    if seconds < 31536000:
        return f"{int(seconds // 86400)} days"
    years = seconds / 31536000
    if years > 1_000_000_000:
        return "Billions of years"
    return f"{int(years):,} years"

def estimate_strength(secret, mode="password", word_count=4):
    if mode == "passphrase":
        entropy = word_count * math.log2(len(WORD_LIST))
    elif mode == "pin":
        entropy = len(secret) * math.log2(10)
    elif mode == "hex":
        entropy = len(secret) * 4
    elif mode == "uuid":
        entropy = 122
    else:
        pool = 0
        if any(c.islower() for c in secret):
            pool += 26
        if any(c.isupper() for c in secret):
            pool += 26
        if any(c.isdigit() for c in secret):
            pool += 10
        if any(not c.isalnum() for c in secret):
            pool += 32
        pool = max(pool, 10)
        entropy = len(secret) * math.log2(pool)

    if entropy < 50:
        rating = "Weak"
    elif entropy < 75:
        rating = "Moderate"
    elif entropy < 100:
        rating = "Strong"
    else:
        rating = "Very Strong"

    return {
        "rating": rating,
        "entropy_bits": round(entropy, 1),
        "estimated_crack_time": estimate_crack_time(entropy)
    }

def copy_to_clipboard(text):
    try:
        if sys.platform == "win32":
            subprocess.run(["clip"], input=text.encode("utf-8"), check=True)
        elif sys.platform == "darwin":
            subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)
        else:
            subprocess.run(["xclip", "-selection", "clipboard"], input=text.encode("utf-8"), check=True)
        return True
    except Exception:
        return False

def interactive_menu():
    print("\n=== QuickPass v2.0 Interactive Wizard ===")
    print("1. Strong Random Password")
    print("2. Memorable Passphrase")
    print("3. Pronounceable Password")
    print("4. Numeric PIN")
    print("5. Hex API Key / Token")
    print("6. UUID v4")
    print("7. Audit an Existing Password")
    choice = input("Select an option (1-7): ").strip() or "1"

    if choice == "7":
        existing = input("Enter password to audit: ")
        info = estimate_strength(existing, mode="password")
        print(f"\nRating:     {info['rating']}")
        print(f"Entropy:    {info['entropy_bits']} bits")
        print(f"Crack Time: {info['estimated_crack_time']}")
        return

    if choice == "2":
        words = int(input("Word count: ").strip() or "4")
        sep = input("Separator [-]: ").strip() or "-"
        cap = input("Capitalize words? (y/n) [y]: ").strip().lower() != "n"
        num = input("Include a random digit? (y/n) [y]: ").strip().lower() != "n"
        secret = generate_passphrase(words=words, separator=sep, capitalize=cap, add_number=num)
        info = estimate_strength(secret, mode="passphrase", word_count=words)
    elif choice == "3":
        length = int(input("Length: ").strip() or "12")
        secret = generate_pronounceable(length=length)
        info = estimate_strength(secret, mode="password")
    elif choice == "4":
        length = int(input("PIN length: ").strip() or "6")
        secret = generate_pin(length=length)
        info = estimate_strength(secret, mode="pin")
    elif choice == "5":
        length = int(input("Byte length: ").strip() or "16")
        secret = generate_hex_token(bytes_length=length)
        info = estimate_strength(secret, mode="hex")
    elif choice == "6":
        secret = generate_uuid_token()
        info = estimate_strength(secret, mode="uuid")
    else:
        length = int(input("Length: ").strip() or "16")
        symbols = input("Include symbols? (y/n) [y]: ").strip().lower() != "n"
        ambig = input("Exclude lookalike chars (0O1lI)? (y/n) [n]: ").strip().lower() == "y"
        secret = generate_password(length=length, use_symbols=symbols, exclude_ambiguous=ambig)
        info = estimate_strength(secret, mode="password")

    print(f"\nGenerated:  {secret}")
    print(f"Strength:   {info['rating']} ({info['entropy_bits']} bits | Crack time: {info['estimated_crack_time']})")
    if input("Copy to clipboard? (y/n) [y]: ").strip().lower() != "n":
        print("Copied to clipboard!" if copy_to_clipboard(secret) else "Clipboard unavailable.")

def main():
    parser = argparse.ArgumentParser(description="QuickPass v2.0 - Secure password, passphrase, and token generator.")
    parser.add_argument("-i", "--interactive", action="store_true", help="Launch interactive guided mode")
    parser.add_argument("-l", "--length", type=int, default=16, help="Length for passwords, PINs, or hex bytes")
    parser.add_argument("--no-upper", action="store_true", help="Exclude uppercase letters")
    parser.add_argument("--no-lower", action="store_true", help="Exclude lowercase letters")
    parser.add_argument("--no-digits", action="store_true", help="Exclude numbers")
    parser.add_argument("--no-symbols", action="store_true", help="Exclude special symbols")
    parser.add_argument("--symbols", type=str, default="!@#$%^&*()-_=+", help="Custom symbol characters")
    parser.add_argument("--no-ambiguous", action="store_true", help="Exclude lookalike characters (0, O, 1, l, I)")

    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--passphrase", action="store_true", help="Generate a multi-word passphrase")
    mode_group.add_argument("--pronounceable", action="store_true", help="Generate a pronounceable password")
    mode_group.add_argument("--pin", action="store_true", help="Generate a numeric PIN")
    mode_group.add_argument("--hex", action="store_true", help="Generate a hex API token")
    mode_group.add_argument("--uuid", action="store_true", help="Generate a UUID v4")
    mode_group.add_argument("--audit", type=str, help="Audit the strength of an existing password")

    parser.add_argument("-w", "--words", type=int, default=4, help="Number of words in passphrase (default: 4)")
    parser.add_argument("--sep", type=str, default="-", help="Passphrase word separator (default: -)")
    parser.add_argument("--capitalize", action="store_true", help="Capitalize passphrase words")
    parser.add_argument("--add-number", action="store_true", help="Append a digit to a passphrase word")
    parser.add_argument("-c", "--count", type=int, default=1, help="Number of items to generate (default: 1)")
    parser.add_argument("--check", action="store_true", help="Display strength and crack-time estimate")
Use code with caution.
parser.add_argument("--json", action="store_true", help="Output results in JSON format")
parser.add_argument("-o", "--output", type=str, help="Save generated output to a file")
parser.add_argument("--copy", action="store_true", help="Copy final generated item to clipboard")
args = parser.parse_args()
if args.interactive:
interactive_menu()
return
if args.audit:
info = estimate_strength(args.audit, mode="password")
if args.json:
print(json.dumps({"password_length": len(args.audit), **info}, indent=2))
else:
print(f"Rating: {info['rating']} | Entropy: {info['entropy_bits']} bits | Crack Time: {info['estimated_crack_time']}")
return
results = []
for _ in range(args.count):
if args.passphrase:
secret = generate_passphrase(words=args.words, separator=args.sep, capitalize=args.capitalize, add_number=args.add_number)
info = estimate_strength(secret, mode="passphrase", word_count=args.words)
elif args.pronounceable:
secret = generate_pronounceable(length=args.length if args.length != 16 else 12)
info = estimate_strength(secret, mode="password")
elif args.pin:
secret = generate_pin(length=args.length if args.length != 16 else 6)
info = estimate_strength(secret, mode="pin")
elif args.hex:
secret = generate_hex_token(bytes_length=args.length)
info = estimate_strength(secret, mode="hex")
elif args.uuid:
secret = generate_uuid_token()
info = estimate_strength(secret, mode="uuid")
else:
secret = generate_password(
length=args.length,
use_upper=not args.no_upper,
use_lower=not args.no_lower,
use_digits=not args.no_digits,
use_symbols=not args.no_symbols,
custom_symbols=args.symbols,
exclude_ambiguous=args.no_ambiguous
)
info = estimate_strength(secret, mode="password")
results.append({"value": secret, **info})
if args.json:
output_text = json.dumps(results, indent=2)
elif args.check:
output_text = "\n".join(
f"{r['value']}  [{r['rating']} | {r['entropy_bits']} bits | {r['estimated_crack_time']}]"
for r in results
)
else:
output_text = "\n".join(r["value"] for r in results)
print(output_text)
if args.output:
with open(args.output, "w", encoding="utf-8") as f:
f.write(output_text + "\n")
print(f"Saved {len(results)} item(s) to {args.output}")
if args.copy and results:
if copy_to_clipboard(results[-1]["value"]):
print("(Copied to clipboard)")
if name == "main":
main()
*   **Commit message:** `Release v2.0.0: Add 20 CLI features including auditor, hex/UUID tokens, JSON export, and interactive wizard`

---

### Commit 2: Update `test_password_gen.py`
Open **`test_password_gen.py`**, click the **pencil icon**, and replace everything with:

```python
import unittest
from password_gen import (
    generate_password,
    generate_passphrase,
    generate_pronounceable,
    generate_pin,
    generate_hex_token,
    generate_uuid_token,
    estimate_strength
)

class TestQuickPassV2(unittest.TestCase):
    def test_password_character_sets(self):
        pwd = generate_password(length=20, use_upper=True, use_lower=True, use_digits=True, use_symbols=True)
        self.assertEqual(len(pwd), 20)
        self.assertTrue(any(c.isupper() for c in pwd))
        self.assertTrue(any(c.islower() for c in pwd))
        self.assertTrue(any(c.isdigit() for c in pwd))

    def test_no_ambiguous(self):
        pwd = generate_password(length=100, exclude_ambiguous=True)
        for char in "0O1lI":
            self.assertNotIn(char, pwd)

    def test_passphrase_options(self):
        phrase = generate_passphrase(words=4, separator="_", capitalize=True, add_number=True)
        parts = phrase.split("_")
        self.assertEqual(len(parts), 4)
        self.assertTrue(any(any(ch.isdigit() for ch in p) for p in parts))

    def test_pronounceable(self):
        pwd = generate_pronounceable(length=10)
        self.assertEqual(len(pwd), 10)
        self.assertTrue(pwd.isalpha())

    def test_pin_and_tokens(self):
        self.assertEqual(len(generate_pin(8)), 8)
        self.assertEqual(len(generate_hex_token(16)), 32)
        self.assertEqual(len(generate_uuid_token()), 36)

    def test_strength_and_crack_time(self):
        weak = estimate_strength("12345")
        strong = estimate_strength("xK9#mP2$vL8@qR4!zW7&")
        self.assertEqual(weak["rating"], "Weak")
        self.assertIn(strong["rating"], ["Strong", "Very Strong"])

if __name__ == "__main__":
    unittest.main()
