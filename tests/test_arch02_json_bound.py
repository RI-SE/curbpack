"""ARCH-02, ARCH2-R02. A saved file larger than 1 MiB is rejected before it is parsed."""

from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from common.canonical import pack_directory_digest
from common.jsonio import dump_text, read_json

ONE_MIB = 1_048_576


class _Seen:
    def __init__(self) -> None:
        self.loaded: list[object] = []
        self.text_paths: list[Path] = []


def _json_of_size(size: int) -> bytes:
    prefix = b'{"k":"'
    suffix = b'"}'
    body = b"x" * (size - len(prefix) - len(suffix))
    return prefix + body + suffix


def _multibyte_over_bound() -> bytes:
    """1,048,577 bytes and 524,293 characters. A character count stays under 1 MiB."""
    prefix = b'{"k":"'
    suffix = b'"}'
    body = "é".encode("utf-8") * 524_284 + b"x"
    data = prefix + body + suffix
    if len(data) != ONE_MIB + 1:
        raise AssertionError(f"byte length is {len(data)}")
    if len(data.decode("utf-8")) > ONE_MIB:
        raise AssertionError("character length is over 1 MiB")
    return data


def _write(directory: Path, name: str, size: int) -> Path:
    path = directory / name
    path.write_bytes(_json_of_size(size))
    return path


def _pretty_over_bound(directory: Path, name: str) -> Path:
    filler = "x" * ONE_MIB
    text = dump_text({"format_version": 1, "k": filler})
    path = directory / name
    path.write_text(text, encoding="utf-8")
    if path.stat().st_size <= ONE_MIB:
        raise AssertionError(f"{path} is not over 1 MiB")
    return path


@contextmanager
def _watch_parser(seen: _Seen):
    """Record each json.loads and Path.read_text, then call the real one."""
    real_loads = json.loads
    real_read_text = Path.read_text

    def loads(payload, *args, **kwargs):
        seen.loaded.append(payload)
        return real_loads(payload, *args, **kwargs)

    def read_text(self, *args, **kwargs):
        seen.text_paths.append(Path(self))
        return real_read_text(self, *args, **kwargs)

    with patch("json.loads", loads), patch.object(Path, "read_text", read_text):
        yield


def _assert_refused_before_parse(test: unittest.TestCase, error: BaseException, path: Path) -> None:
    """The bound raised this error. The parser did not."""
    for link in (error, error.__cause__, error.__context__):
        test.assertNotIsInstance(link, json.JSONDecodeError)
        test.assertNotIsInstance(link, UnicodeDecodeError)
    test.assertIn(str(path), str(error))


def _assert_parser_did_not_receive(test: unittest.TestCase, seen: _Seen, raw: bytes) -> None:
    decoded = None
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError:
        decoded = None
    for payload in seen.loaded:
        if isinstance(payload, str):
            received = decoded is not None and payload == decoded
        elif isinstance(payload, (bytes, bytearray)):
            received = bytes(payload) == raw
        else:
            received = False
        test.assertFalse(received, "json.loads received the oversized file")


def _assert_text_not_read(test: unittest.TestCase, seen: _Seen, path: Path) -> None:
    seen_paths = [item.resolve() for item in seen.text_paths]
    test.assertNotIn(path.resolve(), seen_paths)


class JsonBoundTest(unittest.TestCase):
    def test_read_json_rejects_a_parsable_file_one_byte_over_1_mib(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "pack.json"
        path.write_bytes(_multibyte_over_bound())
        before = path.read_bytes()
        seen = _Seen()
        with _watch_parser(seen):
            with self.assertRaises(ValueError) as caught:
                read_json(path)
        _assert_refused_before_parse(self, caught.exception, path)
        _assert_parser_did_not_receive(self, seen, before)
        _assert_text_not_read(self, seen, path)
        self.assertEqual(path.read_bytes(), before)

    def test_read_json_rejects_invalid_json_over_1_mib_before_parse(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "pack.json"
        path.write_bytes(b"{" + (b"x" * ONE_MIB))
        before = path.read_bytes()
        seen = _Seen()
        with _watch_parser(seen):
            with self.assertRaises(ValueError) as caught:
                read_json(path)
        _assert_refused_before_parse(self, caught.exception, path)
        _assert_parser_did_not_receive(self, seen, before)
        _assert_text_not_read(self, seen, path)
        self.assertEqual(path.read_bytes(), before)

    def test_read_json_reads_a_file_of_exactly_1_mib(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = _write(Path(tmp.name), "pack.json", ONE_MIB)
        self.assertEqual(len(read_json(path)["k"]), ONE_MIB - 8)

    def test_pack_digest_rejects_a_parsable_pack_json_one_byte_over_1_mib(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        path = root / "pack.json"
        path.write_bytes(_multibyte_over_bound())
        before = path.read_bytes()
        seen = _Seen()
        with _watch_parser(seen):
            with self.assertRaises(ValueError) as caught:
                pack_directory_digest(root)
        _assert_refused_before_parse(self, caught.exception, path)
        _assert_parser_did_not_receive(self, seen, before)
        self.assertEqual(path.read_bytes(), before)

    def test_pack_digest_rejects_invalid_pack_json_over_1_mib_before_parse(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        path = root / "pack.json"
        path.write_bytes(b"{" + (b"x" * ONE_MIB))
        before = path.read_bytes()
        seen = _Seen()
        with _watch_parser(seen):
            with self.assertRaises(ValueError) as caught:
                pack_directory_digest(root)
        _assert_refused_before_parse(self, caught.exception, path)
        _assert_parser_did_not_receive(self, seen, before)
        self.assertEqual(path.read_bytes(), before)

    def test_pack_digest_reads_a_pack_json_of_exactly_1_mib(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        path = _write(root, "pack.json", ONE_MIB)
        before = path.read_bytes()
        digest = pack_directory_digest(root)
        self.assertEqual(len(digest), 64)
        self.assertEqual(path.read_bytes(), before)

    def test_pack_digest_reads_a_non_json_member_of_exactly_1_mib(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _write(root, "pack.json", 32)
        member = root / "evidence.bin"
        member.write_bytes(b"\xff" * ONE_MIB)
        before = member.read_bytes()
        digest = pack_directory_digest(root)
        self.assertEqual(len(digest), 64)
        self.assertEqual(member.read_bytes(), before)

    def test_pack_digest_rejects_a_non_json_member_over_1_mib(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _write(root, "pack.json", 32)
        member = root / "evidence.bin"
        member.write_bytes(b"\xff" * (ONE_MIB + 1))
        before = member.read_bytes()
        seen = _Seen()
        with _watch_parser(seen):
            with self.assertRaises(ValueError) as caught:
                pack_directory_digest(root)
        _assert_refused_before_parse(self, caught.exception, member)
        _assert_parser_did_not_receive(self, seen, before)
        self.assertEqual(member.read_bytes(), before)

    def test_pack_digest_rejects_a_versioned_file_over_1_mib(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _write(root, "pack.json", 32)
        other = _pretty_over_bound(root, "requirement.json")
        before = other.read_bytes()
        seen = _Seen()
        with _watch_parser(seen):
            with self.assertRaises(ValueError) as caught:
                pack_directory_digest(root)
        _assert_refused_before_parse(self, caught.exception, other)
        _assert_parser_did_not_receive(self, seen, before)
        self.assertEqual(other.read_bytes(), before)
