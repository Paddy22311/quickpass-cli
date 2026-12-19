# QuickPass CLI v2.0

A zero-dependency Python command-line utility for generating cryptographically secure passwords, memorable passphrases, PINs, API tokens, and security audits.

## Key Features
- **Flexible Password Generator:** Customize length, character pools (`--no-upper`, `--no-lower`, `--no-digits`, `--no-symbols`), custom symbol sets (`--symbols`), and exclude lookalike characters (`--no-ambiguous`).
- **Memorable Passphrases:** Generate multi-word passphrases with custom separators, capitalization, and optional numbers (`--passphrase --capitalize --add-number`).
- **Developer & Security Tokens:** Generate numeric PINs (`--pin`), pronounceable passwords (`--pronounceable`), hexadecimal API keys (`--hex`), and UUID v4 strings (`--uuid`).
- **Entropy & Crack-Time Auditor:** Estimate bit strength and GPU brute-force crack times (`--check`), or audit existing passwords (`--audit`).
- **Automation & Workflow Ready:** Supports bulk generation (`--count`), file export (`--output`), JSON formatting (`--json`), clipboard copying (`--copy`), and an interactive wizard (`--interactive`).

## Quick Start Examples

Launch the guided interactive wizard:
```bash
python password_gen.py --interactive
```

Generate a 20-character password with strength & crack-time analysis:
```bash
python password_gen.py -l 20 --no-ambiguous --check --copy
```

Generate a capitalized 4-word passphrase with a number:
```bash
python password_gen.py --passphrase -w 4 --capitalize --add-number
```

Generate 5 hex API keys in JSON format and save to a file:
```bash
python password_gen.py --hex -l 24 --count 5 --json --output keys.json
```

Audit an existing password:
```bash
python password_gen.py --audit "CorrectHorseBatteryStaple!"
```
