"""Validate challenge definitions: python -m hackin_challenges [directory]"""

import argparse
import sys
from pathlib import Path

from hackin_challenges.loader import load_challenges


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate challenges without starting Docker.")
    parser.add_argument("directory", nargs="?", type=Path, default=Path("challenges"))
    directory = parser.parse_args().directory
    if not directory.is_dir():
        parser.error(f"{directory} is not a directory")

    result = load_challenges(directory)
    for challenge in result.challenges:
        state = "" if challenge.manifest.published else " (unpublished)"
        print(f"ok       {challenge.manifest.id}{state}")
    for problem in result.problems:
        print(f"INVALID  {directory / problem.path}")
        for line in problem.message.splitlines():
            print(f"         {line}")
    print(f"{len(result.challenges)} valid, {len(result.problems)} invalid")
    return 1 if result.problems else 0


if __name__ == "__main__":
    sys.exit(main())
