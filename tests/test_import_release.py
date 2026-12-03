# SPDX-License-Identifier: BSD-3-Clause
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import app_version
import import_release as installer


def fixture_files():
    files = {name: b'fixture\n' for name in installer.LOCAL_REQUIRED}
    index = b'<title>Tetorica MEA8000 Synth</title><script type="module" src="synth.js"></script>'
    files['index.html'] = b'<a href="./synth-mea8000/index.html">Open</a>'
    files[f'{installer.APP}/index.html'] = index
    return files


class ReleaseImportTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def make_zip(self, name, files):
        path = self.root / name
        with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for entry, data in files.items():
                archive.writestr(entry, data)
        return path

    def make_version_files(self):
        cargo = self.root / 'src-tauri'
        cargo.mkdir()
        (self.root / 'package.json').write_text(json.dumps({'name': 'speech-test', 'version': '0.0.1'}))
        (self.root / 'package-lock.json').write_text(json.dumps({
            'name': 'speech-test', 'version': '0.0.1', 'packages': {'': {'version': '0.0.1'}},
        }))
        (cargo / 'tauri.conf.json').write_text(json.dumps({
            'productName': 'Tetorica MEA8000 Synth', 'version': '0.0.1',
        }))
        (cargo / 'Cargo.toml').write_text('[package]\nname = "speech-test"\nversion = "0.0.1"\n')
        (cargo / 'Cargo.lock').write_text(
            'version = 4\n[[package]]\nname = "speech-test"\nversion = "0.0.1"\n'
            '[[package]]\nname = "dependency"\nversion = "1.2.3"\n'
        )

    def test_import_pins_bytes_and_records_deliberate_edits(self):
        files = fixture_files()
        lock = installer.import_release(self.root, self.make_zip('known.zip', files))
        self.assertEqual(installer.check(self.root), lock)
        for name, original in files.items():
            self.assertEqual((self.root / 'dist' / name).read_bytes(), original, name)

        module = f'{installer.APP}/synth.js'
        (self.root / 'dist' / module).write_bytes(b'// A local edit\n')
        with self.assertRaisesRegex(ValueError, 'unrecorded changes'):
            installer.check(self.root)
        changes = installer.record_local_changes(self.root)
        self.assertEqual(set(changes['files']), {module})
        self.assertEqual(installer.check(self.root), lock)

    def test_import_updates_app_and_lock_versions_independently_of_zip_name(self):
        self.make_version_files()
        dependencies = app_version.dependency_snapshot(self.root)
        lock = installer.import_release(self.root, self.make_zip('unchanged-dev.zip', fixture_files()), '0.1.2')
        app_version.verify_metadata(self.root, '0.1.2')
        self.assertEqual(app_version.dependency_snapshot(self.root), dependencies)
        self.assertEqual(lock['archive'], 'unchanged-dev.zip')

    def test_invalid_release_keeps_existing_dist_and_versions(self):
        self.make_version_files()
        files = fixture_files()
        lock = installer.import_release(self.root, self.make_zip('known.zip', files))
        del files[f'{installer.APP}/worklet.js']
        with self.assertRaisesRegex(ValueError, 'missing: synth-mea8000/worklet.js'):
            installer.import_release(self.root, self.make_zip('missing.zip', files), '0.1.2')
        self.assertEqual(installer.check(self.root), lock)
        app_version.verify_metadata(self.root, '0.0.1')

    def test_import_rejects_traversal_and_case_insensitive_duplicates(self):
        files = fixture_files()
        for name, pattern in [('../outside', 'Unsafe release file path'),
                              ('INDEX.HTML', 'Duplicate ZIP entry')]:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, pattern):
                installer.import_release(self.root, self.make_zip('bad.zip', {**files, name: b'extra'}))
        self.assertFalse((self.root / 'dist').exists())


if __name__ == '__main__':
    unittest.main()
