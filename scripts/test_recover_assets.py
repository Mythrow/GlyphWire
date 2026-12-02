import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from recover_assets import checked, entries, pack, recover, target


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / 'source'
        self.source.mkdir()
        self.dest = self.root / 'dest'
        self.dest.mkdir()
        self.archive = self.root / 'backup.zip'
        self.data = b'example asset bytes'
        self.e = {'path': 'brand/example.dat', 'bytes': len(self.data), 'group': 'core',
                  'gitBlob': hashlib.sha1(f'blob {len(self.data)}\0'.encode() + self.data).hexdigest(),
                  'sha256': hashlib.sha256(self.data).hexdigest(), 'urls': []}
        self.m = {'schemaVersion': 1, 'version': 'test', 'assets': [self.e]}
        p = self.source / self.e['path']
        p.parent.mkdir()
        p.write_bytes(self.data)

    def test_round_trip(self):
        pack(self.source, self.archive, self.m, [self.e])
        self.assertEqual(recover(self.dest, self.m, [self.e], [self.archive]), 1)
        self.assertEqual((self.dest / self.e['path']).read_bytes(), self.data)
        self.assertEqual(recover(self.dest, self.m, [self.e]), 0)

    def test_missing(self):
        with self.assertRaisesRegex(ValueError, 'missing verified assets'):
            recover(self.dest, self.m, [self.e])

    def test_corruption(self):
        with self.assertRaisesRegex(ValueError, 'identity mismatch'):
            checked(b'wrong', self.e)
        (self.source / self.e['path']).write_bytes(b'wrong')
        with self.assertRaises(ValueError):
            pack(self.source, self.archive, self.m, [self.e])
        self.assertFalse(self.archive.exists())

    def test_local_mismatch(self):
        pack(self.source, self.archive, self.m, [self.e])
        p = self.dest / self.e['path']
        p.parent.mkdir()
        p.write_bytes(b'wrong')
        with self.assertRaises(ValueError):
            recover(self.dest, self.m, [self.e], [self.archive])
        self.assertEqual(p.read_bytes(), b'wrong')

    def test_manifest_mismatch(self):
        pack(self.source, self.archive, self.m, [self.e])
        with self.assertRaisesRegex(ValueError, 'manifest differs'):
            recover(self.dest, {**self.m, 'version': 'other'}, [self.e], [self.archive])

    def test_traversal(self):
        for name in ('../outside', '/tmp/outside', 'brand\\outside'):
            with self.assertRaises(ValueError):
                target(self.dest, name)

    def test_unexpected_archive_member(self):
        pack(self.source, self.archive, self.m, [self.e])
        with ZipFile(self.archive, 'a') as z:
            z.writestr('../outside', b'bad')
        with self.assertRaisesRegex(ValueError, 'unexpected archive'):
            recover(self.dest, self.m, [self.e], [self.archive])

    def test_group_validation(self):
        self.assertEqual(entries(self.m, {'core'}), [self.e])
        with self.assertRaises(ValueError):
            entries(self.m, {'unknown'})


if __name__ == '__main__':
    unittest.main()
