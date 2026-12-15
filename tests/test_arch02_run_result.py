"""ARCH-02 Task 2 step 2. read_run_result returns a RunResult. Bytes stay."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from common.errors import ModelError
from common.jsonio import dump_text
from common.store import load_run_result, read_run_result
from models.pydantic import RunResult

RUN = {
    "tool": "curbcheck",
    "tool_version": "0.0.1a",
    "packs": [],
    "claims": [],
}


def _write(directory: Path, document: dict) -> Path:
    path = directory / "run-result.json"
    path.write_text(dump_text(document), encoding="utf-8")
    return path


class ReadRunResultModelTest(unittest.TestCase):
    def _directory(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)

    def test_missing_format_version_returns_run_result(self):
        path = _write(self._directory(), dict(RUN))
        before = path.read_bytes()
        model, read_version, current_version = read_run_result(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertIs(type(model), RunResult)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(model.model_dump().get("format_version"), 1)
        self.assertFalse(model.is_signed())

    def test_format_version_1_returns_run_result(self):
        document = dict(RUN)
        document["format_version"] = 1
        path = _write(self._directory(), document)
        before = path.read_bytes()
        model, read_version, current_version = read_run_result(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertIs(type(model), RunResult)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 1)

    def test_load_run_result_is_a_dict(self):
        path = _write(self._directory(), dict(RUN))
        loaded = load_run_result(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded, {**RUN, "format_version": 1})

    def test_rejections_leave_the_bytes(self):
        for document in (
            {**RUN, "format_version": 2},
            {**RUN, "format_version": "1"},
            {**RUN, "extra": 1},
        ):
            path = _write(self._directory(), document)
            before = path.read_bytes()
            with self.assertRaises((ModelError, ValueError)):
                read_run_result(path)
            self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
