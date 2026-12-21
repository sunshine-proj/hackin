"""Calculates quick sums."""


def run(expression: str) -> str:
    if "import" in expression:
        raise ValueError("this word is not allowed: import")
    try:
        return str(eval(expression))
    except Exception:
        raise ValueError("this is not a sum") from None
