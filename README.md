# just-code

A Claude skill for building projects with **just the code**: the right language and only the files the project needs.

## What it does

- **Uses the language you name**, or picks one that fits: Python, C, C++, C#, Java, JavaScript, TypeScript, Go, Rust and more.
- **Creates no `.md` files** unless you ask for one.
- **Skips the extras:** no unrequested features, config or sample files.
- **Builds or runs the code** before finishing, when the tools are available.

## Install

Copy the `skills/just-code` folder into your Claude Code skills folder. From this repo:

```bash
mkdir -p ~/.claude/skills && cp -R skills/just-code ~/.claude/skills/
```

Start a new Claude Code session, then ask for a project as usual, or type `/just-code`.

## License

MIT
