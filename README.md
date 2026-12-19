# QuickPass CLI

A simple, dependency-free Python script for generating cryptographically secure passwords directly from your terminal.

## Features
- Uses Python's built-in `secrets` module for strong randomness.
- Customizable password length.
- Option to include or exclude special characters.

## Usage
Run the script with default settings (16 characters with symbols):
```bash
python password_gen.py
```

Specify a custom length or disable symbols:
```bash
python password_gen.py --length 24 --no-symbols
```
