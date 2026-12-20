"""SYS-05: Studio installs both programs; checker-only installation stays independent.
REL-03: a successful install writes the user-file installation block; a failed install does not write a new tag.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

_PUBLISHED_AT = '2026-12-18T12:00:00Z'
_CREATED_USER = {
    'bind': {'host': '127.0.0.1', 'port': 8770},
    'model': {
        'endpoint': 'http://127.0.0.1:11434',
        'api_key': '',
        'name': 'qwen3-coder:30b',
        'temperature': 0.2,
    },
    'prompts': {'interpret': None, 'discovery_hints': None},
    'paths': {
        'temp_dir': '.curbpack/tmp',
        'extract_work_dir': '.curbpack/extract',
        'keys_file': None,
    },
    'researcher_mode': False,
}
_EXISTING_USER = {
    'bind': {'host': '10.0.0.8', 'port': 9001},
    'model': {
        'endpoint': 'http://127.0.0.1:11434',
        'api_key': '',
        'name': 'kept-model',
        'temperature': 0.2,
    },
    'prompts': {'interpret': None, 'discovery_hints': None},
    'paths': {
        'temp_dir': '.curbpack/tmp',
        'extract_work_dir': 'user-extract',
        'keys_file': None,
    },
    'researcher_mode': True,
    'releases': {'check_for_updates': False, 'include_prerelease': False},
}


class InstallerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        spec = importlib.util.spec_from_file_location('package_installers', ROOT / 'scripts/build/package_installers.py')
        self.builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.builder)
        self.builder.build(self.root / 'installers')
        self.release = self.root / 'release'
        self.release.mkdir()
        self.destination = self.root / 'installed programs'
        self.destination.mkdir()
        (self.destination / 'curbpack-studio').write_bytes(b'old studio')
        (self.destination / 'curbcheck').write_bytes(b'old checker')
        lines = []
        for host in ('macos-arm64', 'linux-x64'):
            for name in ('curbpack-studio', 'curbcheck'):
                asset = f'{name}-{host}'
                data = f'new {asset}'.encode()
                (self.release / asset).write_bytes(data)
                lines.append(f'{hashlib.sha256(data).hexdigest()}  {asset}')
        (self.release / 'SHA256SUMS').write_text('\n'.join(lines) + '\n')
        commands = self.root / 'commands'
        commands.mkdir()
        self.home = self.root / 'home'
        self.home.mkdir()
        fixtures = {
            'uname': '#!/bin/sh\ncase "$1" in -s) echo "$TEST_OS";; -m) echo "$TEST_ARCH";; esac\n',
            'getconf': '#!/bin/sh\nprintf "%s\\n" "$TEST_LIBC"\n',
            'curl': (
                '#!/bin/sh\n'
                'set -eu\n'
                'url=""\n'
                'out=""\n'
                'prev=""\n'
                'for arg in "$@"; do\n'
                '  if [ "$prev" = "-o" ]; then out=$arg; fi\n'
                '  case "$arg" in http*) url=$arg ;; esac\n'
                '  prev=$arg\n'
                'done\n'
                'printf "%s\\n" "$url" >> "$CURL_LOG"\n'
                'case "$url" in\n'
                '  */releases/latest) printf "https://github.com/RI-SE/curbpack/releases/tag/test-release" ;;\n'
                '  */releases/tags/*)\n'
                '    tag=${url##*/}\n'
                '    if [ "${PUBLISHED_AT-}" = missing ]; then\n'
                '      body=$(printf \'{"tag_name":"%s"}\' "$tag")\n'
                '    elif [ -n "${PUBLISHED_AT-}" ]; then\n'
                '      body=$(printf \'{"tag_name":"%s","published_at":"%s"}\' "$tag" "$PUBLISHED_AT")\n'
                '    else\n'
                '      body=$(printf \'{"tag_name":"%s","published_at":"%s"}\' "$tag" "2026-12-18T12:00:00Z")\n'
                '    fi\n'
                '    if [ -n "$out" ] && [ "$out" != "/dev/null" ]; then printf "%s\\n" "$body" > "$out"; else printf "%s\\n" "$body"; fi\n'
                '    ;;\n'
                '  *) cp "$RELEASE_FIXTURE/${url##*/}" "$out" ;;\n'
                'esac\n'
            ),
        }
        for name, script in fixtures.items():
            path = commands / name
            path.write_bytes(script.encode())
            path.chmod(0o755)
        self.env = dict(os.environ, PATH=str(commands) + os.pathsep + os.environ['PATH'],
                        RELEASE_FIXTURE=self.release.as_posix(), TEST_OS='Linux', TEST_ARCH='x86_64', TEST_LIBC='glibc 2.35',
                        CURBPACK_VERSION='test-release', CURBPACK_INSTALL_DIR=self.destination.as_posix(),
                        CURL_LOG=(self.root / 'downloads.log').as_posix(), HOME=self.home.as_posix())

    def run_installer(self, product='studio'):
        script = self.root / 'installers' / f'install-{product}.sh'
        return subprocess.run(['sh', script.as_posix()], env=self.env, capture_output=True, text=True)

    def user_file(self):
        return self.home / '.curbpack' / 'curbpack-studio.json'

    def write_user_file(self, document):
        path = self.user_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document, indent=2) + '\n', encoding='utf-8')
        return path

    def read_user_file(self):
        return json.loads(self.user_file().read_text(encoding='utf-8'))

    def assert_no_install_marker(self):
        self.assertFalse((self.destination / 'curbpack-install.txt').exists())

    def test_studio_installs_both_programs_with_stable_names_on_each_unix_host(self):
        for system, machine, host in [('Linux', 'x86_64', 'linux-x64'), ('Darwin', 'arm64', 'macos-arm64')]:
            with self.subTest(system=system):
                self.env.update(TEST_OS=system, TEST_ARCH=machine)
                result = self.run_installer()
                self.assertEqual(result.returncode, 0, result.stderr)
                for name in ('curbpack-studio', 'curbcheck'):
                    self.assertEqual((self.destination / name).read_bytes(), f'new {name}-{host}'.encode())
                    if os.name != 'nt':
                        self.assertTrue(os.access(self.destination / name, os.X_OK))

    def test_checker_only_installer_preserves_existing_studio(self):
        result = self.run_installer('curbcheck')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'old studio')
        self.assertEqual((self.destination / 'curbcheck').read_bytes(), b'new curbcheck-linux-x64')

    def test_bad_second_download_preserves_both_existing_programs(self):
        (self.release / 'curbcheck-linux-x64').write_bytes(b'tampered')
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'old studio')
        self.assertEqual((self.destination / 'curbcheck').read_bytes(), b'old checker')

    def test_missing_asset_preserves_existing_programs(self):
        (self.release / 'curbcheck-linux-x64').unlink()
        self.assertNotEqual(self.run_installer().returncode, 0)
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'old studio')

    def test_missing_checksum_preserves_existing_programs(self):
        (self.release / 'SHA256SUMS').write_text('')
        self.assertNotEqual(self.run_installer().returncode, 0)
        self.assertEqual((self.destination / 'curbcheck').read_bytes(), b'old checker')

    def test_unsupported_architecture_is_rejected(self):
        self.env['TEST_ARCH'] = 'aarch64'
        self.assertNotEqual(self.run_installer().returncode, 0)
        self.assertEqual((self.destination / 'curbcheck').read_bytes(), b'old checker')

    def test_latest_is_resolved_to_one_specific_tag(self):
        self.env['CURBPACK_VERSION'] = 'latest'
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('test-release', result.stdout)

    def test_installer_package_contains_four_standalone_scripts_and_checksums(self):
        folder = self.root / 'installers'
        names = {'install-studio.sh', 'install-studio.ps1', 'install-curbcheck.sh', 'install-curbcheck.ps1'}
        self.assertEqual({p.name for p in folder.iterdir()}, names | {'SHA256SUMS'})
        for line in (folder / 'SHA256SUMS').read_text().splitlines():
            digest, name = line.split('  ')
            self.assertEqual(hashlib.sha256((folder / name).read_bytes()).hexdigest(), digest)

    def test_pinned_version_is_used_for_every_download(self):
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        urls = (self.root / 'downloads.log').read_text().splitlines()
        download_urls = [url for url in urls if '/releases/download/test-release/' in url]
        tag_urls = [url for url in urls if url.endswith('/releases/tags/test-release')]
        self.assertEqual(len(download_urls), 3)
        self.assertEqual(tag_urls, ['https://api.github.com/repos/RI-SE/curbpack/releases/tags/test-release'])
        self.assertEqual(len(urls), 4)
        self.assertTrue(all(
            '/releases/download/test-release/' in url or url.endswith('/releases/tags/test-release')
            for url in urls
        ))

    def test_reinstall_updates_selected_programs_and_removes_staging_files(self):
        self.assertEqual(self.run_installer().returncode, 0)
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({p.name for p in self.destination.iterdir()}, {'curbpack-studio', 'curbcheck'})
        self.assertEqual((self.destination / 'curbcheck').read_bytes(), b'new curbcheck-linux-x64')

    def test_existing_command_on_path_needs_no_path_instruction(self):
        self.env['PATH'] = str(self.destination) + os.pathsep + self.env['PATH']
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('Add this directory', result.stdout)

    def test_default_unix_destination_without_writing_to_the_real_home(self):
        self.env.pop('CURBPACK_INSTALL_DIR')
        # Stop before the first installation write; record the real default argument.
        mkdir = self.root / 'commands' / 'mkdir'
        mkdir.write_bytes(b'#!/bin/sh\nprintf "%s\\n" "$2" > "$DESTINATION_LOG"\nexit 1\n')
        mkdir.chmod(0o755)
        self.env['DESTINATION_LOG'] = (self.root / 'destination.log').as_posix()
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        actual = (self.root / 'destination.log').read_text().strip()
        shell_home = subprocess.check_output(['sh', '-c', 'printf "%s" "$HOME"'], env=self.env, text=True)
        self.assertEqual(actual, shell_home + '/.local/bin')

    def test_invalid_tag_is_rejected_before_any_download(self):
        self.env['CURBPACK_VERSION'] = '../invalid'
        self.assertNotEqual(self.run_installer().returncode, 0)
        self.assertFalse((self.root / 'downloads.log').exists())

    def test_directory_in_place_of_a_program_is_not_overwritten(self):
        (self.destination / 'curbcheck').unlink()
        (self.destination / 'curbcheck').mkdir()
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'old studio')
        self.assertTrue((self.destination / 'curbcheck').is_dir())

    def test_unsupported_linux_libc_stops_before_downloading_or_replacing_programs(self):
        for libc in ('musl 1.2.5', 'glibc 2.31', ''):
            with self.subTest(libc=libc):
                self.env['TEST_LIBC'] = libc
                result = self.run_installer()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('glibc 2.35 or newer', result.stderr)
                self.assertFalse((self.root / 'downloads.log').exists())
                self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'old studio')
                self.assertEqual((self.destination / 'curbcheck').read_bytes(), b'old checker')

    def test_rel3_r05_successful_install_writes_installation_and_keeps_user_settings(self):
        """REL3-R05: a successful install writes format_version 1 and installation, and keeps existing settings."""
        path = self.write_user_file(_EXISTING_USER)
        before_settings = json.loads(path.read_text(encoding='utf-8'))
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        written = self.read_user_file()
        self.assertEqual(written['format_version'], 1)
        self.assertIs(type(written['format_version']), int)
        self.assertEqual(written['installation']['tag'], 'test-release')
        self.assertEqual(written['installation']['published_at'], _PUBLISHED_AT)
        self.assertEqual(written['installation']['directory'], self.destination.as_posix())
        self.assertEqual(written['installation']['programs'], ['curbpack-studio', 'curbcheck'])
        for key in ('bind', 'model', 'prompts', 'paths', 'researcher_mode', 'releases'):
            self.assertEqual(written[key], before_settings[key])
        self.assert_no_install_marker()
        from discovery.studio import load_user_studio
        loaded = load_user_studio(self.home)
        self.assertEqual(loaded['installation']['tag'], 'test-release')

    def test_rel3_r05_missing_user_file_is_created_with_installation_and_release_defaults(self):
        """REL3-R05: a first install with no user file creates format_version 1, installation, and both release keys true."""
        self.assertFalse(self.user_file().exists())
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        written = self.read_user_file()
        self.assertEqual(written['format_version'], 1)
        self.assertIs(type(written['format_version']), int)
        self.assertEqual(written['installation']['tag'], 'test-release')
        self.assertEqual(written['installation']['published_at'], _PUBLISHED_AT)
        self.assertEqual(written['installation']['directory'], self.destination.as_posix())
        self.assertEqual(written['installation']['programs'], ['curbpack-studio', 'curbcheck'])
        self.assertIs(written['releases']['check_for_updates'], True)
        self.assertIs(written['releases']['include_prerelease'], True)
        for key, value in _CREATED_USER.items():
            self.assertEqual(written[key], value)
        self.assert_no_install_marker()
        from discovery.studio import load_user_studio
        loaded = load_user_studio(self.home)
        self.assertEqual(loaded['installation']['tag'], 'test-release')
        self.assertIs(loaded['releases']['check_for_updates'], True)

    def test_rel3_r05_checker_only_install_names_only_the_selected_program(self):
        """REL3-R05: a checker-only install writes installation.programs naming only curbcheck."""
        self.write_user_file(_EXISTING_USER)
        result = self.run_installer('curbcheck')
        self.assertEqual(result.returncode, 0, result.stderr)
        written = self.read_user_file()
        self.assertEqual(written['installation']['programs'], ['curbcheck'])
        self.assertEqual(written['installation']['tag'], 'test-release')
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'old studio')
        self.assert_no_install_marker()

    def test_rel3_r05_unix_installer_does_not_require_python(self):
        """REL3-R05: the Unix installer writes the user file without Python."""
        for name in ('python', 'python3'):
            stub = self.root / 'commands' / name
            stub.write_bytes(b'#!/bin/sh\necho "the Unix installer must not require Python" >&2\nexit 1\n')
            stub.chmod(0o755)
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read_user_file()['installation']['tag'], 'test-release')

    def test_rel3_r06_failed_checksum_does_not_write_a_new_tag(self):
        """REL3-R06: a failed checksum leaves installation.tag and published_at unchanged."""
        document = dict(_EXISTING_USER)
        document['format_version'] = 1
        document['installation'] = {
            'tag': 'previous-release',
            'published_at': '2026-12-01T00:00:00Z',
            'directory': self.destination.as_posix(),
            'programs': ['curbpack-studio', 'curbcheck'],
        }
        path = self.write_user_file(document)
        before = path.read_bytes()
        (self.release / 'curbcheck-linux-x64').write_bytes(b'tampered')
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        written = self.read_user_file()
        self.assertEqual(written['installation']['tag'], 'previous-release')
        self.assertEqual(written['installation']['published_at'], '2026-12-01T00:00:00Z')
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'old studio')

    def test_rel3_r06_failure_after_one_program_was_replaced_does_not_write_the_new_tag(self):
        """REL3-R06: if a program file was already replaced, the new tag is still not written."""
        document = dict(_EXISTING_USER)
        document['format_version'] = 1
        document['installation'] = {
            'tag': 'previous-release',
            'published_at': '2026-12-01T00:00:00Z',
            'directory': self.destination.as_posix(),
            'programs': ['curbpack-studio', 'curbcheck'],
        }
        self.write_user_file(document)
        mover = self.root / 'commands' / 'mv'
        mover.write_bytes(
            b'#!/bin/sh\n'
            b'for dest; do :; done\n'
            b'case "$dest" in */curbcheck) echo "mv failed for curbcheck" >&2; exit 1 ;; esac\n'
            b'exec /bin/mv "$@"\n'
        )
        mover.chmod(0o755)
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'new curbpack-studio-linux-x64')
        written = self.read_user_file()
        self.assertEqual(written['installation']['tag'], 'previous-release')
        self.assertEqual(written['installation']['published_at'], '2026-12-01T00:00:00Z')

    def test_rel3_r06_metadata_save_failure_reports_failure(self):
        """REL3-R06: if the programs were installed but the user file could not be saved, the installer reports failure."""
        document = dict(_EXISTING_USER)
        document['format_version'] = 1
        document['installation'] = {
            'tag': 'previous-release',
            'published_at': '2026-12-01T00:00:00Z',
            'directory': self.destination.as_posix(),
            'programs': ['curbpack-studio', 'curbcheck'],
        }
        path = self.write_user_file(document)
        user_dir = path.parent
        self.addCleanup(lambda: user_dir.chmod(stat.S_IRWXU))
        self.addCleanup(lambda: path.chmod(stat.S_IRUSR | stat.S_IWUSR))
        mover = self.root / 'commands' / 'mv'
        mover.write_bytes(
            b'#!/bin/sh\n'
            b'for dest; do :; done\n'
            b'/bin/mv "$@" || exit $?\n'
            b'case "$dest" in\n'
            b'  */curbpack-studio|*/curbcheck)\n'
            b'    chmod a-w "$HOME/.curbpack/curbpack-studio.json"\n'
            b'    chmod a-w "$HOME/.curbpack"\n'
            b'    ;;\n'
            b'esac\n'
        )
        mover.chmod(0o755)
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'new curbpack-studio-linux-x64')
        self.assertEqual((self.destination / 'curbcheck').read_bytes(), b'new curbcheck-linux-x64')
        written = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(written['installation']['tag'], 'previous-release')
        self.assertEqual(written['installation']['published_at'], '2026-12-01T00:00:00Z')

    def test_rel3_r05_missing_published_at_replaces_no_program_and_writes_no_installation(self):
        """REL3-R05: a missing GitHub published_at fails the install before programs are replaced."""
        document = dict(_EXISTING_USER)
        document['format_version'] = 1
        document['installation'] = {
            'tag': 'previous-release',
            'published_at': '2026-12-01T00:00:00Z',
            'directory': self.destination.as_posix(),
            'programs': ['curbpack-studio', 'curbcheck'],
        }
        path = self.write_user_file(document)
        before = path.read_bytes()
        self.env['PUBLISHED_AT'] = 'missing'
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'old studio')
        self.assertEqual((self.destination / 'curbcheck').read_bytes(), b'old checker')
        self.assertEqual(path.read_bytes(), before)

    def test_rel3_r05_invalid_published_at_replaces_no_program_and_writes_no_installation(self):
        """REL3-R05: an invalid GitHub published_at fails the install before programs are replaced."""
        document = dict(_EXISTING_USER)
        document['format_version'] = 1
        document['installation'] = {
            'tag': 'previous-release',
            'published_at': '2026-12-01T00:00:00Z',
            'directory': self.destination.as_posix(),
            'programs': ['curbpack-studio', 'curbcheck'],
        }
        path = self.write_user_file(document)
        before = path.read_bytes()
        self.env['PUBLISHED_AT'] = 'not-a-time'
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.destination / 'curbpack-studio').read_bytes(), b'old studio')
        self.assertEqual((self.destination / 'curbcheck').read_bytes(), b'old checker')
        self.assertEqual(path.read_bytes(), before)
