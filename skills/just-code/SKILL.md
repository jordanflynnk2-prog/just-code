---
name: just-code
description: Builds software projects as code only, in the right language, with no leaked API keys and no unrequested Markdown files. Use this skill whenever the user asks to build, create, make, scaffold or start a project, app, script, bot, game, API, website, CLI or tool in any language (Python, C, C++, C#, Java, JavaScript, TypeScript, Go, Rust and others), or to add a feature that uses an API key, token, password or database login, even if they never mention secrets or documentation.
---

# Just Code

Deliver a working project made of only the files it needs, with every secret kept out of the code.

## 1. Pick the language

Use the language the user names. In an existing project, match what is already there. Otherwise choose the one that fits the job best and say which in one line. Use several languages only when the project really needs them, such as a web page with a server.

## 2. Write only what is needed

Every file should be there because the project would not build, run or stay safe without it.

- Create source files, plus the build or dependency file the language needs (`requirements.txt`, `package.json`, `Makefile`, `CMakeLists.txt`, `pom.xml`, `.csproj`). A single-file program with no dependencies usually needs just the one file.
- Do not create `.md` files: no README, summary, changelog, guide or notes. The user wants code, and run instructions fit in the chat reply. Create one only if the user explicitly asks for it. Leave existing `.md` files alone.
- Leave out unrequested extras: sample data, Docker or CI config, placeholder files, unused helpers and features. Add tests only when asked or when the project already has them.
- Finish the code. No `TODO` stubs standing in for something the user asked for.
- Comment only where the code cannot explain itself.

## 3. Keep secrets out

A key in source code leaks as soon as the code is pushed or shared, and stays in git history after it is deleted. So code reads secrets from the environment at run time:

| Language | Read a secret |
|---|---|
| Python | `os.environ["API_KEY"]` |
| JavaScript / TypeScript (server) | `process.env.API_KEY` |
| Java | `System.getenv("API_KEY")` |
| C / C++ | `getenv("API_KEY")` |
| C# | `Environment.GetEnvironmentVariable("API_KEY")` |
| Go | `os.Getenv("API_KEY")` |
| Rust | `std::env::var("API_KEY")` |

When a project uses a secret:

- Stop with a clear error naming the missing variable. Never fall back to a hardcoded value.
- Add `.env.example` with variable names and empty values, and a `.gitignore` that covers `.env`. Extend an existing `.gitignore` instead of replacing it. Leave the real `.env` for the user to fill in.
- Make sure something loads `.env`, or tell the user to export the variable. Most languages do not read `.env` on their own.
- Never print, log or return a secret, including inside error messages and URLs.
- Never put a secret in code sent to users: browser JavaScript, mobile apps or desktop binaries. Build-time variables such as `VITE_*` and `NEXT_PUBLIC_*` end up in the browser too. Call the API from a small server that holds the key.

If the user pastes a real key in chat, do not write it to any file or repeat it. Use an environment variable, and suggest they replace the key, since it has now been shared.

A project with no secrets needs no `.env.example`.

## 4. Check before finishing

1. Build or run the project if the tools are available, and fix what breaks. Remove build output afterwards.
2. Run the scanner bundled with this skill on the project folder:

   ```
   python3 <this skill's folder>/scripts/scan_secrets.py <project folder>
   ```

   It exits with 1 if it finds a likely secret or an `.env` that git does not ignore. Fix real findings and scan again. If Python is unavailable, search the files for hardcoded keys yourself. The scanner matches known patterns, so a clean result does not replace following section 3.
3. List the files and delete any that section 2 rules out, but only ones you created.

## 5. Reply

Keep it short: what was built, the command to run it, and any environment variables to set. Say plainly if something was not built or tested.
