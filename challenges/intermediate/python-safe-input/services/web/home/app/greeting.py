"""Shows what a greeting will look like."""

from settings import SIGNING_KEY  # noqa: F401 - signs the letters that are sent


class User:
    def __init__(self, name: str) -> None:
        self.name = name


def run(template: str) -> str:
    try:
        return template.format(user=User("Sam"), ticket=1042)
    except (AttributeError, IndexError, KeyError, TypeError) as error:
        raise ValueError(f"this template does not work: {error}") from None
