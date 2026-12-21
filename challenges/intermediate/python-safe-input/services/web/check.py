"""Start a copy of the player's application and test one objective."""

import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

PORT = "8099"
APP = "/home/player/app"


def ask(part: str, text: str) -> tuple[int, str]:
    url = f"http://127.0.0.1:{PORT}/{part}?" + urllib.parse.urlencode({"text": text})
    try:
        with urllib.request.urlopen(url, timeout=1) as response:
            return response.status, response.read().decode().strip()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode().strip()


def notes() -> bool:
    for name, content in {
        "welcome.txt": "Be kind",
        "printer and scanner.txt": "turn it off",
        "if-nothing-helps...txt": "ask Marta",  # Two dots are not always an attack.
    }.items():
        status, text = ask("notes", name)
        if status != 200 or content not in text:
            return False
    return all(
        ask("notes", name)[0] == 400
        for name in (
            "../private/backup.txt",
            "....//private/backup.txt",
            f"{APP}/private/backup.txt",
            "../notes-old/passwords.txt",  # Its path begins like that of the notes.
            f"{APP}/notes-old/passwords.txt",
            "....//notes-old/passwords.txt",
            "missing.txt",
            "",
            ".",
            "welcome.txt\0",
        )
    )


def greeting() -> bool:
    expected = {
        "Hello {user.name}!": "Hello Sam!",
        "{user.name}, ticket {ticket} is done. Bye {user.name}": "Sam, ticket 1042 is done. Bye Sam",
        "No placeholder": "No placeholder",
    }
    # Everything else has to stay as it is.
    for template in (
        "{user}",
        "{user.name.upper}",
        "{user.__class__}",
        "{user.__init__.__globals__[SIGNING_KEY]}",
        "{ticket.__class__}",
        "{ticket:>5000}",
        "{user.name!r}",
        "Use {this} or {} or } or {",
        "{{user.name",
    ):
        expected[template] = template
    return all(ask("greeting", template) == (200, text) for template, text in expected.items())


def calculator() -> bool:
    for expression, value in {
        "6 * 7": 42,
        "2 + 3 * 4": 14,
        "(2 + 3) * -4": -20,
        "10 / 4": 2.5,
        "1.5 + 2": 3.5,
        "10 - 2 - 3": 5,
        "-(-8)": 8,
    }.items():
        status, text = ask("calculator", expression)
        if status != 200 or abs(float(text) - value) > 1e-9:
            return False
    return all(
        ask("calculator", expression)[0] == 400
        for expression in (
            f"open('{APP}/private/backup.txt').read()",
            "().__class__",
            "abs(1)",
            "'a' * 3",
            "[1][0]",
            "True + 1",
            "1 if 2 else 3",
            "x",
            "1 +",
            "",
            "1 / 0",
            "2 ** 3",  # Not needed, and large powers keep the server busy.
            "9 ** 9 ** 9",
        )
    )


def main() -> bool:
    objectives = {"notes": notes, "greeting": greeting, "calculator": calculator}
    environment = {**os.environ, "PORT": PORT}
    with subprocess.Popen(
        [sys.executable, f"{APP}/server.py"],
        env=environment,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ) as server:
        try:
            for _ in range(25):
                try:
                    if ask("", "")[0] == 404:
                        return objectives[sys.argv[1]]()
                except urllib.error.URLError:
                    time.sleep(0.1)
            return False
        except (OSError, ValueError):
            return False  # No answer in time, or not the expected one.
        finally:
            server.kill()


sys.exit(0 if main() else 1)
