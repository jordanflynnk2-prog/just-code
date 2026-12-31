---
name: just-code
description: Builds software projects as just the code, in the right language, with no unrequested Markdown files or extras. Use this skill whenever the user asks to build, create, make, scaffold or start a project, app, script, bot, game, API, website, CLI or tool in any language (Python, C, C++, C#, Java, JavaScript, TypeScript, Go, Rust and others), or to add a feature to one, even if they never mention documentation.
---

# Just Code

Deliver a working project made of only the code it needs.

## 1. Pick the language

Use the language the user names. In an existing project, match what is already there. Otherwise choose the one that fits the job best and say which in one line. Use several languages only when the project really needs them, such as a web page with a server.

## 2. Write only what is needed

Every file should be there because the project would not build or run without it.

- Create source files, plus the build or dependency file the language needs (`requirements.txt`, `package.json`, `Makefile`, `CMakeLists.txt`, `pom.xml`, `.csproj`). A single-file program with no dependencies usually needs just the one file.
- Do not create `.md` files: no README, summary, changelog, guide or notes. The user wants code, and run instructions fit in the chat reply. Create one only if the user explicitly asks for it. Leave existing `.md` files alone.
- Leave out unrequested extras: sample data, Docker or CI config, placeholder files, unused helpers and features. Add tests only when asked or when the project already has them.
- Finish the code. No `TODO` stubs standing in for something the user asked for.
- Comment only where the code cannot explain itself.

## 3. Check before finishing

1. Build or run the project if the tools are available, and fix what breaks. Remove build output afterwards.
2. List the files and delete any that section 2 rules out, but only ones you created.

## 4. Reply

Keep it short: what was built and the command to run it. Say plainly if something was not built or tested.
