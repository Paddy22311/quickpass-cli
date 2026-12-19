import secrets
import string
import argparse
import math

WORD_LIST = [
    "amber", "anchor", "atlas", "badger", "bamboo", "beacon", "breeze", "canyon",
    "cedar", "cipher", "comet", "copper", "coral", "crimson", "crystal", "delta",
    "dragon", "eclipse", "emerald", "falcon", "flint", "forest", "fossil", "galaxy",
    "glacier", "granite", "harbor", "horizon", "indigo", "island", "jasper", "lantern",
    "marble", "meadow", "meteor", "nebula", "nectar", "obsidian", "onyx", "orchid",
    "panther", "pebble", "phoenix", "pioneer", "planet", "prism", "quartz", "raven",
    "redwood", "ripple", "saffron", "sapphire", "shadow", "silver", "solstice", "spark",
    "spruce", "summit", "tempest", "thistle", "thunder", "timber", "topaz", "velvet"
]

def generate_password(length=16, use_symbols=True, exclude_ambiguous=False):
    characters = string.ascii_letters + string.digits
    if use_symbols:
        characters += "!@#$%^&*()-_=+"
    if exclude_ambiguous:
        for ch in "0O1lI":
            characters = characters.replace(ch, "")
    return "".join(secrets.choice(characters) for _ in range(length))

def generate_passphrase(words=4, separator="-"):
    chosen = [secrets.choice(WORD_LIST) for _ in range(words)]
    return separator.join(chosen)

def estimate_strength(secret, is_passphrase=False, word_count=4):
    if is_passphrase:
        entropy = word_count * math.log2(len(WORD_LIST))
    else:
        pool = 62
        if any(c in "!@#$%^&*()-_=+" for c in secret):
            pool += 14
        entropy = len(secret) * math.log2(pool)

    if entropy < 50:
        rating = "Weak"
    elif entropy < 75:
        rating = "Moderate"
    elif entropy < 100:
        rating = "Strong"
    else:
        rating = "Very Strong"
    return f"{rating} (~{int(entropy)} bits of entropy)"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate secure passwords or memorable passphrases.")
    parser.add_argument("-l", "--length", type=int, default=16, help="Password length (default: 16)")
    parser.add_argument("--no-symbols", action="store_true", help="Exclude special symbols")
    parser.add_argument("--no-ambiguous", action="store_true", help="Exclude lookalike characters (0, O, 1, l, I)")
    parser.add_argument("--passphrase", action="store_true", help="Generate a multi-word passphrase instead")
    parser.add_argument("-w", "--words", type=int, default=4, help="Number of words in passphrase (default: 4)")
    parser.add_argument("-c", "--count", type=int, default=1, help="Number of passwords to generate (default: 1)")
    parser.add_argument("--check", action="store_true", help="Display estimated password strength")
    args = parser.parse_args()

    for _ in range(args.count):
        if args.passphrase:
            result = generate_passphrase(words=args.words)
            strength = estimate_strength(result, is_passphrase=True, word_count=args.words)
        else:
            result = generate_password(
                length=args.length,
                use_symbols=not args.no_symbols,
                exclude_ambiguous=args.no_ambiguous
            )
            strength = estimate_strength(result)

        if args.check:
            print(f"{result}  [{strength}]")
        else:
            print(result)
