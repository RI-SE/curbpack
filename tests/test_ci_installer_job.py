"""CI installer tests run with the same Python packages as local make test.

make pr runs make test in .venv, where requirements.txt is installed.
The package-installers job must install those packages before it runs
the installer tests. Otherwise a green make pr can still fail on CI.
"""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"


def _job_block(workflow: str, job: str) -> str:
    marker = f"  {job}:\n"
    start = workflow.find(marker)
    if start < 0:
        raise AssertionError(f"CI workflow has no {job} job")
    rest = workflow[start + len(marker) :]
    next_job = rest.find("\n  ")
    while next_job >= 0:
        line = rest[next_job + 1 :].split("\n", 1)[0]
        if line.startswith("  ") and not line.startswith("    ") and line.endswith(":"):
            return rest[:next_job]
        next_job = rest.find("\n  ", next_job + 1)
    return rest


class InstallerCiJobTest(unittest.TestCase):
    def test_package_installers_installs_studio_requirements_before_unix_tests(self):
        job = _job_block(WORKFLOW.read_text(encoding="utf-8"), "package-installers")
        install_at = job.find("python -m pip install -r requirements-dev.txt")
        unix_test_at = job.find("make test-installers")
        self.assertNotEqual(install_at, -1, job)
        self.assertNotEqual(unix_test_at, -1, job)
        self.assertLess(install_at, unix_test_at)
