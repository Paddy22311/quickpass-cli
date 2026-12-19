import secrets
import string
import argparse

def generate_password(length=16, use_symbols=True):
    characters = string.ascii_letters + string.digits
    if use_symbols:
        characters += "!@#$%^&*()-_=+"
    return "".join(secrets.choice(characters) for _ in range(length))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a secure random password.")
    parser.add_argument("-l", "--length", type=int, default=16, help="Password length (default: 16)")
    parser.add_argument("--no-symbols", action="store_true", help="Exclude special symbols")
    args = parser.parse_args()

    print(generate_password(length=args.length, use_symbols=not args.no_symbols))
