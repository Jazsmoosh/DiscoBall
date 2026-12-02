from pathlib import Path

import pytest

from discoball.processor import _transfer_file


def test_hardlink_keeps_source(tmp_path: Path) -> None:
    src = tmp_path / "original.mkv"
    dst = tmp_path / "linked.mkv"
    src.write_bytes(b"movie data")

    _transfer_file(src, dst, "hardlink")

    assert src.read_bytes() == b"movie data"
    assert dst.read_bytes() == b"movie data"
    assert src.stat().st_ino == dst.stat().st_ino


def test_hardlink_refuses_symlink(tmp_path: Path) -> None:
    target = tmp_path / "actual.mkv"
    src = tmp_path / "alias.mkv"
    dst = tmp_path / "linked.mkv"
    target.write_bytes(b"movie data")
    src.symlink_to(target)

    with pytest.raises(ValueError, match="symbolic link"):
        _transfer_file(src, dst, "hardlink")

    assert src.is_symlink()
    assert not dst.exists()


def test_hardlink_does_not_move_on_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    src = tmp_path / "original.mkv"
    dst = tmp_path / "linked.mkv"
    src.write_bytes(b"movie data")

    def fail(*args: object, **kwargs: object) -> None:
        raise OSError("cross-device hardlink prohibited")

    monkeypatch.setattr("discoball.processor.os.link", fail)

    with pytest.raises(OSError, match="cross-device"):
        _transfer_file(src, dst, "hardlink")

    assert src.exists()
    assert not dst.exists()


def test_copy_preserves_source(tmp_path: Path) -> None:
    src = tmp_path / "original.mkv"
    dst = tmp_path / "copy.mkv"
    src.write_bytes(b"movie data")

    _transfer_file(src, dst, "copy")

    assert src.exists()
    assert dst.read_bytes() == src.read_bytes()
