"""The migrator edits files in place, so it must not change bytes it did not mean to."""

from __future__ import annotations

from swizzle.lab.adapters.pydantic_v2 import (
    _apply_pydantic_v2_migrations,
    _snapshot_python_files,
)

MODEL = (
    b"from pydantic import BaseModel, validator\n\n"
    b"class A(BaseModel):\n"
    b"    x: int\n\n"
    b'    @validator("x")\n'
    b"    def check(cls, v):\n"
    b"        return v\n"
)


def test_a_file_that_is_not_utf8_is_left_exactly_as_it_was(tmp_path):
    original = b'# -*- coding: latin-1 -*-\nNAME = "Jos\xe9"\n' + MODEL
    target = tmp_path / "m.py"
    target.write_bytes(original)
    assert _apply_pydantic_v2_migrations(tmp_path) == []
    assert target.read_bytes() == original


def test_windows_line_endings_survive_a_migration(tmp_path):
    target = tmp_path / "m.py"
    target.write_bytes(MODEL.replace(b"\n", b"\r\n"))
    assert _apply_pydantic_v2_migrations(tmp_path) == ["m.py"]
    migrated = target.read_bytes()
    assert b"field_validator" in migrated
    assert migrated.count(b"\n") == migrated.count(b"\r\n")


def test_the_snapshot_sees_a_change_to_a_byte_that_is_not_text(tmp_path):
    target = tmp_path / "m.py"
    target.write_bytes(b'NAME = "Jos\xe9"\n')
    before = _snapshot_python_files(tmp_path)
    target.write_bytes(b'NAME = "Jos"\n')
    assert _snapshot_python_files(tmp_path) != before
