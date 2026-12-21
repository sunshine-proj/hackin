"""Export and import challenge packs: python -m hackin_challenges.packs --help

A pack is a ZIP file with pack.json and one directory for each challenge. Packs are
untrusted input. Importing only copies files, after checking them with the same rules
as every other challenge. Nothing is built or run.
"""

import argparse
import json
import shutil
import stat
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from hackin_challenges.loader import Challenge, load_challenges

FORMAT = 1
MAX_FILES = 1000
MAX_PACK_BYTES = 20 * 1024**2
CHUNK_BYTES = 64 * 1024


class PackError(Exception):
    """The pack cannot be used. The message is shown to the operator."""


def export_pack(root: Path, challenge_ids: list[str], target: Path) -> list[str]:
    """Write the challenges to a new pack, or all of them if no IDs are given."""
    available = {c.manifest.id: c for c in load_challenges(root).challenges}
    unknown = sorted(set(challenge_ids) - available.keys())
    if unknown:
        raise PackError(f"unknown or invalid challenges: {', '.join(unknown)}")
    chosen = [available[i] for i in sorted(set(challenge_ids) or available)]
    if not chosen:
        raise PackError("there are no challenges to export")
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED) as archive:
        ids = [challenge.manifest.id for challenge in chosen]
        archive.writestr("pack.json", json.dumps({"format": FORMAT, "challenges": ids}, indent=2))
        for challenge in chosen:
            for path in sorted(challenge.directory.rglob("*")):
                if path.is_file() and not path.is_symlink():
                    archive.write(path, path.relative_to(root))
    return ids


def import_pack(root: Path, source: Path) -> list[Path]:
    """Check a pack and copy its challenges below root. Returns the new directories."""
    with tempfile.TemporaryDirectory() as temporary:
        extracted = Path(temporary) / "pack"
        extracted.mkdir()
        try:
            with zipfile.ZipFile(source) as archive:
                extract(archive, extracted)
        except zipfile.BadZipFile:
            raise PackError("this is not a ZIP file") from None
        expected = read_index(extracted)

        result = load_challenges(extracted)
        if result.problems:
            details = "\n".join(f"{p.path}: {p.message}" for p in result.problems)
            raise PackError(f"the pack has invalid challenges:\n{details}")
        if {challenge.manifest.id for challenge in result.challenges} != expected:
            raise PackError("pack.json does not match the challenges in the pack")
        check_conflicts(root, extracted, result.challenges)

        added = []
        for challenge in result.challenges:
            target = root / challenge.directory.relative_to(extracted)
            shutil.copytree(challenge.directory, target)
            added.append(target)
        return added


def extract(archive: zipfile.ZipFile, target: Path) -> None:
    """Extract regular files only, with limits on their number, size, and location."""
    entries = [entry for entry in archive.infolist() if not entry.is_dir()]
    if len(entries) > MAX_FILES:
        raise PackError(f"the pack has more than {MAX_FILES} files")
    remaining = MAX_PACK_BYTES
    for entry in entries:
        path = PurePosixPath(entry.filename)
        mode = entry.external_attr >> 16
        if path.is_absolute() or ".." in path.parts or "\\" in entry.filename:
            raise PackError(f"unsafe path in the pack: {entry.filename!r}")
        if mode and stat.S_IFMT(mode) not in (0, stat.S_IFREG):
            raise PackError(f"the pack may only contain files: {entry.filename!r}")
        if path != PurePosixPath("pack.json") and len(path.parts) < 3:
            raise PackError(f"unexpected file in the pack: {entry.filename!r}")
        destination = target.joinpath(*path.parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            # Counts what is really extracted, because the sizes in the archive can lie.
            with archive.open(entry) as reader, destination.open("xb") as writer:
                while chunk := reader.read(CHUNK_BYTES):
                    remaining -= len(chunk)
                    if remaining < 0:
                        raise PackError(f"the pack is larger than {MAX_PACK_BYTES // 1024**2} MiB")
                    writer.write(chunk)
        except FileExistsError:
            raise PackError(f"duplicate file in the pack: {entry.filename!r}") from None
        except (RuntimeError, NotImplementedError):
            raise PackError("encrypted or unusual ZIP files are not supported") from None
        destination.chmod(0o755 if mode & 0o100 else 0o644)


def read_index(directory: Path) -> set[str]:
    try:
        index = json.loads((directory / "pack.json").read_text(encoding="utf-8"))
        if index["format"] != FORMAT:
            raise PackError(f"unsupported pack format: {index['format']!r}")
        return set(index["challenges"])
    except (OSError, ValueError, KeyError, TypeError):
        raise PackError("pack.json is missing or invalid") from None


def check_conflicts(root: Path, extracted: Path, challenges: list[Challenge]) -> None:
    existing = {challenge.manifest.id for challenge in load_challenges(root).challenges}
    for challenge in challenges:
        if challenge.manifest.id in existing:
            raise PackError(f"{challenge.manifest.id} already exists")
        directory = challenge.directory.relative_to(extracted)
        if (root / directory).exists():
            raise PackError(f"the directory {directory} already exists")


def main() -> int:
    parser = argparse.ArgumentParser(description="Export and import challenge packs.")
    parser.add_argument("--directory", type=Path, default=Path("challenges"))
    commands = parser.add_subparsers(dest="command", required=True)
    export = commands.add_parser("export", help="write challenges to a new pack")
    export.add_argument("pack", type=Path)
    export.add_argument("challenges", nargs="*", metavar="ID", help="default: all challenges")
    importer = commands.add_parser("import", help="add the challenges of a pack")
    importer.add_argument("pack", type=Path)
    arguments = parser.parse_args()

    try:
        if arguments.command == "export":
            ids = export_pack(arguments.directory, arguments.challenges, arguments.pack)
            print(f"Exported {', '.join(ids)}.")
            print("The pack contains the solutions and flags. Do not give it to players.")
        else:
            for directory in import_pack(arguments.directory, arguments.pack):
                print(f"Added {directory}")
            print("Read the files before you continue, above all every Dockerfile: building")
            print("an image runs its commands on this computer, with internet access.")
    except (PackError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
