"""The help desk tool. Vulnerable on purpose: do not reuse any of this code."""

import json
from pathlib import Path

from flask import Flask, render_template, request

NOTES = Path("/app/notes")
SETTINGS = json.loads(Path("/app/settings.json").read_text())

app = Flask(__name__)


class User:
    def __init__(self, name: str) -> None:
        self.name = name


@app.get("/")
def index() -> str:
    return render_template("index.html", notes=sorted(path.name for path in NOTES.iterdir()))


@app.get("/notes")
def notes() -> str:
    name = request.args.get("name", "")
    # Flaw: removing "../" can create a new "../", and absolute paths are not covered.
    name = name.replace("../", "")
    if not name.endswith(".txt"):
        return show("Notes", "Error: only .txt files can be opened.")
    try:
        return show("Notes", (NOTES / name).read_text())
    except (OSError, ValueError) as error:
        return show("Notes", f"Error: {error}")


@app.get("/greeting")
def greeting() -> str:
    template = request.args.get("template", "Hello {user.name}!")
    # Flaw: a format string from outside can reach any attribute of its arguments.
    try:
        return show("Greeting", template.format(user=User("Sam")))
    except (AttributeError, IndexError, KeyError, TypeError, ValueError) as error:
        return show("Greeting", f"Error: {type(error).__name__}: {error}")


@app.get("/calculator")
def calculator() -> str:
    expression = request.args.get("expression", "")
    if "import" in expression:
        return show("Calculator", "Error: this word is not allowed: import")
    # Flaw: eval runs any Python expression, whatever a blocklist removes.
    try:
        return show("Calculator", str(eval(expression)))  # noqa: S307
    except Exception as error:
        return show("Calculator", f"Error: {type(error).__name__}: {error}")


def show(title: str, text: str) -> str:
    return render_template("result.html", title=title, text=text)
