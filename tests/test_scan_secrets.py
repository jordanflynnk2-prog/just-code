import os
import subprocess
import sys
import tempfile
import unittest

SCANNER = os.path.join(
    os.path.dirname(__file__), "..", "skills", "just-code", "scripts", "scan_secrets.py"
)
# Fake values, joined at run time so secret scanners do not flag this file.
OPENAI = "sk-" + "proj-" + "a1B2" * 8
AWS = "AKIA" + "ABCD1234" * 2
GITHUB = "ghp" + "_" + "a1B2" * 9
RANDOM = "q8Zt" + "71LmPx" * 2


class ScannerTest(unittest.TestCase):
    def scan(self, files):
        with tempfile.TemporaryDirectory() as folder:
            for name, text in files.items():
                with open(os.path.join(folder, name), "w") as handle:
                    handle.write(text)
            return subprocess.run(
                [sys.executable, SCANNER, folder],
                stdout=subprocess.PIPE, universal_newlines=True,
            )

    def test_finds_leaks(self):
        cases = {
            "a.py": f'client = Client("{OPENAI}")',
            "b.py": f'API_KEY = "{RANDOM}"',
            "c.py": f'key = os.environ.get("X", "{GITHUB}")',
            "d.c": f'#define API_KEY "{RANDOM}"',
            "e.cpp": f'const std::string apiKey = "{RANDOM}";',
            "f.java": f'private static final String AWS = "{AWS}";',
            "g.cs": f'string password = "{RANDOM}";',
            "h.ts": f'const token: string = "{RANDOM}";',
            "i.go": f'apiKey := "{RANDOM}"',
            "j.json": f'{{"api_key": "{RANDOM}"}}',
            "k.py": f'DB = "postgres://admin:{RANDOM}@db/app"',
            "l.pem": "-----BEGIN RSA " + "PRIVATE KEY-----",
        }
        for name, text in cases.items():
            with self.subTest(name):
                result = self.scan({name: text})
                self.assertEqual(result.returncode, 1, result.stdout)
                for secret in (OPENAI, RANDOM, GITHUB, AWS):
                    self.assertNotIn(secret, result.stdout)

    def test_allows_safe_code(self):
        cases = {
            "a.py": 'API_KEY = os.environ["WEATHER_API_KEY"]',
            "b.js": "const apiKey = process.env.API_KEY;",
            "c.java": 'String apiKey = System.getenv("API_KEY");',
            "d.c": 'const char *api_key = getenv("API_KEY");',
            "e.cs": 'var token = Environment.GetEnvironmentVariable("API_TOKEN");',
            "f.py": 'api_key = "your-api-key-here"',
            "g.py": 'TOKEN_NAME = "WEATHER_API_TOKEN"',
            ".env.example": "API_KEY=\n",
        }
        for name, text in cases.items():
            with self.subTest(name):
                result = self.scan({name: text})
                self.assertEqual(result.returncode, 0, result.stdout)

    def test_env_file_must_be_ignored(self):
        env = f"API_KEY={RANDOM}\n"
        self.assertEqual(self.scan({".env": env}).returncode, 1)
        self.assertEqual(self.scan({".env": env, ".gitignore": ".env\n"}).returncode, 0)


if __name__ == "__main__":
    unittest.main()
