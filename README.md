# just-code

A Claude skill for building projects with **just the code**: the right language, only the files the project needs, and no leaked API keys.

## What it does

- **Keeps secrets out of code.** Keys are read from environment variables, `.env` is added to `.gitignore`, and keys never go in browser code.
- **Creates no `.md` files** unless you ask for one.
- **Uses the language you name**, or picks one that fits: Python, C, C++, C#, Java, JavaScript, TypeScript, Go, Rust and more.
- **Scans the result** for hardcoded secrets before finishing.

## Install

Copy the `skills/just-code` folder into your Claude Code skills folder. From this repo:

```bash
mkdir -p ~/.claude/skills && cp -R skills/just-code ~/.claude/skills/
```

Start a new Claude Code session, then ask for a project as usual, or type `/just-code`.

## Use the scanner on its own

Needs Python 3.6 or later, with nothing to install.

```bash
python3 skills/just-code/scripts/scan_secrets.py path/to/project
```

It exits with 1 if it finds a likely secret or an `.env` file that git does not ignore. It matches common patterns in current files, so it can miss unusual secrets and does not check git history.

## Run the tests

```bash
python3 -m unittest discover tests
```

## License

MIT
