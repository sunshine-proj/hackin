"""Shows a note from the directory notes."""

from pathlib import Path

NOTES = Path(__file__).parent / "notes"


def run(name: str) -> str:
    # Leave the directory? Not with us!
    name = name.replace("../", "")
    if not name.endswith(".txt"):
        raise ValueError("only .txt files can be opened")
    try:
        return (NOTES / name).read_text()
    except OSError:
        raise ValueError("no such note") from None
