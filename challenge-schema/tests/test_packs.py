import json
import stat
import zipfile
from collections.abc import Callable
from pathlib import Path

import pytest

from hackin_challenges import load_challenges, packs
from hackin_challenges.packs import PackError, export_pack, import_pack

ID = "beginner-example-001"


@pytest.fixture
def pack(root: Path, tmp_path: Path) -> Path:
    path = tmp_path / "pack.zip"
    export_pack(root, [ID], path)
    return path


@pytest.fixture
def empty(tmp_path: Path) -> Path:
    path = tmp_path / "other"
    path.mkdir()
    return path


def test_a_pack_can_be_moved_to_another_platform(
    example: Path, root: Path, tmp_path: Path, empty: Path
) -> None:
    script = example / "services/web/run.sh"
    script.write_text("#!/bin/sh\n")
    script.chmod(0o755)
    export_pack(root, [], tmp_path / "all.zip")

    [added] = import_pack(empty, tmp_path / "all.zip")

    assert [c.manifest.id for c in load_challenges(empty).challenges] == [ID]
    files = sorted(path.relative_to(example) for path in example.rglob("*"))
    assert sorted(path.relative_to(added) for path in added.rglob("*")) == files
    assert (added / "services/web/run.sh").stat().st_mode & 0o111
    assert not (added / "README.md").stat().st_mode & 0o111


def test_unknown_challenges_cannot_be_exported(root: Path, tmp_path: Path) -> None:
    with pytest.raises(PackError, match="nope"):
        export_pack(root, ["nope"], tmp_path / "x.zip")


def test_existing_challenges_are_not_replaced(root: Path, pack: Path, example: Path) -> None:
    with pytest.raises(PackError, match="already exists"):
        import_pack(root, pack)

    (example / "challenge.yml").write_text("broken: [")
    with pytest.raises(PackError, match="directory beginner/example already exists"):
        import_pack(root, pack)


def link(archive: zipfile.ZipFile) -> None:
    entry = zipfile.ZipInfo("beginner/example/link")
    entry.external_attr = (stat.S_IFLNK | 0o777) << 16
    archive.writestr(entry, "/etc/passwd")


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda a: a.writestr("../evil", "x"), "unsafe path"),
        (lambda a: a.writestr("beginner/example/../../../evil", "x"), "unsafe path"),
        (lambda a: a.writestr("/etc/evil", "x"), "unsafe path"),
        (lambda a: a.writestr("..\\evil", "x"), "unsafe path"),
        (link, "only contain files"),
        (lambda a: a.writestr("evil.py", "x"), "unexpected file"),
        (lambda a: a.writestr("beginner/other/challenge.yml", "x: 1"), "invalid challenges"),
    ],
)
def test_unsafe_packs_are_refused(
    pack: Path, empty: Path, change: Callable[[zipfile.ZipFile], object], message: str
) -> None:
    with zipfile.ZipFile(pack, "a") as archive:
        change(archive)

    with pytest.raises(PackError, match=message):
        import_pack(empty, pack)

    assert list(empty.iterdir()) == []
    assert not (empty.parent / "evil").exists()


def test_packs_that_expand_too_much_are_refused(
    pack: Path, empty: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(packs, "MAX_PACK_BYTES", 100_000)
    with zipfile.ZipFile(pack, "a", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("beginner/example/zeros", bytes(10_000_000))
    assert pack.stat().st_size < 100_000

    with pytest.raises(PackError, match="larger than"):
        import_pack(empty, pack)


@pytest.mark.parametrize("index", [None, "[]", '{"format": 2}', "{"])
def test_a_pack_needs_a_valid_index(empty: Path, tmp_path: Path, index: str | None) -> None:
    with zipfile.ZipFile(tmp_path / "bad.zip", "w") as archive:
        if index is not None:
            archive.writestr("pack.json", index)

    with pytest.raises(PackError, match="pack"):
        import_pack(empty, tmp_path / "bad.zip")


def test_the_index_must_match_the_content(pack: Path, empty: Path, tmp_path: Path) -> None:
    other = tmp_path / "other.zip"
    with zipfile.ZipFile(pack) as source, zipfile.ZipFile(other, "w") as target:
        for entry in source.infolist():
            data = source.read(entry)
            if entry.filename == "pack.json":
                data = json.dumps({"format": 1, "challenges": ["something-else"]}).encode()
            target.writestr(entry, data)

    with pytest.raises(PackError, match="does not match"):
        import_pack(empty, other)


def test_other_files_are_refused(empty: Path, tmp_path: Path) -> None:
    (tmp_path / "x.zip").write_text("not a zip")

    with pytest.raises(PackError, match="not a ZIP"):
        import_pack(empty, tmp_path / "x.zip")
