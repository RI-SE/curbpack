"""REL-03: a successful install writes installation.status OK, and the loader keeps that field."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest

from discovery.studio import load_user_studio, save_user_studio, user_studio_file
import tests.test_installers as installer_tests
from tests.test_rel03_studio_file import _INSTALLATION, _on_disk_user, _user_form, user_from_form


class Rel03InstallationStatusTest(unittest.TestCase):
    def setUp(self):
        self.installer = installer_tests.InstallerTest(
            "test_studio_installs_both_programs_with_stable_names_on_each_unix_host"
        )
        self.installer.setUp()
        self.addCleanup(self.installer.doCleanups)

    def test_rel3_r05_successful_install_writes_status_ok(self):
        """REL3-R05: a successful install writes installation.status OK."""
        self.installer.write_user_file(
            {
                **json.loads(json.dumps(_on_disk_user())),
                "releases": {"check_for_updates": False, "include_prerelease": False},
            }
        )
        result = self.installer.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        written = self.installer.read_user_file()
        self.assertIn("status", written["installation"])
        self.assertEqual(written["installation"]["status"], "OK")
        loaded = load_user_studio(self.installer.home)
        self.assertEqual(loaded["installation"]["status"], "OK")

    def test_rel3_r05_first_install_writes_status_ok(self):
        """REL3-R05: a first install with no user file writes installation.status OK."""
        self.assertFalse(self.installer.user_file().exists())
        result = self.installer.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        written = self.installer.read_user_file()
        self.assertIn("status", written["installation"])
        self.assertEqual(written["installation"]["status"], "OK")
        loaded = load_user_studio(self.installer.home)
        self.assertEqual(loaded["installation"]["status"], "OK")

    def test_rel3_loader_accepts_status_and_keeps_a_missing_status(self):
        """REL3-R05: the loader accepts installation.status and does not invent it when absent."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = tmp.name
        path = user_studio_file(home)
        path.parent.mkdir(parents=True)
        missing = _on_disk_user()
        missing["format_version"] = 1
        missing["installation"] = copy.deepcopy(_INSTALLATION)
        path.write_text(json.dumps(missing, indent=2) + "\n", encoding="utf-8")
        before = path.read_bytes()
        loaded = load_user_studio(home)
        self.assertEqual(loaded["installation"], _INSTALLATION)
        self.assertNotIn("status", loaded["installation"])
        self.assertEqual(path.read_bytes(), before)

        present = copy.deepcopy(missing)
        present["installation"]["status"] = "OK"
        path.write_text(json.dumps(present, indent=2) + "\n", encoding="utf-8")
        before = path.read_bytes()
        loaded = load_user_studio(home)
        self.assertEqual(loaded["installation"]["status"], "OK")
        self.assertEqual(loaded["installation"]["tag"], _INSTALLATION["tag"])
        self.assertEqual(loaded["installation"]["published_at"], _INSTALLATION["published_at"])
        self.assertEqual(loaded["installation"]["directory"], _INSTALLATION["directory"])
        self.assertEqual(loaded["installation"]["programs"], _INSTALLATION["programs"])
        self.assertEqual(path.read_bytes(), before)

        updating = copy.deepcopy(missing)
        updating["installation"]["status"] = "updating to test-release"
        path.write_text(json.dumps(updating, indent=2) + "\n", encoding="utf-8")
        before = path.read_bytes()
        loaded = load_user_studio(home)
        self.assertEqual(loaded["installation"]["status"], "updating to test-release")
        self.assertEqual(loaded["installation"]["tag"], _INSTALLATION["tag"])
        self.assertEqual(loaded["installation"]["published_at"], _INSTALLATION["published_at"])
        self.assertEqual(loaded["installation"]["directory"], _INSTALLATION["directory"])
        self.assertEqual(loaded["installation"]["programs"], _INSTALLATION["programs"])
        self.assertEqual(path.read_bytes(), before)

    def test_rel3_settings_save_keeps_installation_status(self):
        """REL3-R05: a Studio settings save keeps installation.status."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = tmp.name
        path = user_studio_file(home)
        path.parent.mkdir(parents=True)
        document = _on_disk_user()
        document["installation"] = copy.deepcopy(_INSTALLATION)
        document["installation"]["status"] = "OK"
        document["releases"] = {"check_for_updates": True, "include_prerelease": True}
        path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
        save_user_studio(user_from_form(_user_form()), home)
        written = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(written["installation"]["status"], "OK")
        self.assertEqual(written["installation"]["tag"], _INSTALLATION["tag"])
        self.assertEqual(written["installation"]["published_at"], _INSTALLATION["published_at"])
        self.assertEqual(written["installation"]["directory"], _INSTALLATION["directory"])
        self.assertEqual(written["installation"]["programs"], _INSTALLATION["programs"])


if __name__ == "__main__":
    unittest.main()
