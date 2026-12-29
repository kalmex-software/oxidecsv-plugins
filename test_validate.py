import json
from pathlib import Path
import shutil
import tempfile
import unittest
import subprocess
import validate


class Submissions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.dest = self.root / 'plugins/community/example/trim-edges'
        shutil.copytree(Path(__file__).parent/'templates/column-transform',self.dest)
        (self.dest/'LICENSE').write_text('SPDX-License-Identifier: MIT\nTest fixture only')
        self.manifest = self.dest / 'plugin.toml'

    def test_package(self):
        _,data = validate.validate(self.dest)
        self.assertEqual(json.loads(data)['manifest']['publisher'],'example')

    def test_restricted_fields(self):
        original = self.manifest.read_text()
        for a,b in [('apiVersion = 1','apiVersion = 2'),('appendColumns','export'),('example"','kalmex"'),('main.luau','../main.luau'),('1.0.0','latest')]:
            with self.subTest(b=b):
                self.manifest.write_text(original.replace(a,b))
                with self.assertRaises(ValueError):
                    validate.validate(self.dest)

    def test_symlink(self):
        script=self.dest/'main.luau'
        script.unlink()
        script.symlink_to(self.manifest)
        with self.assertRaises(ValueError):
            validate.validate(self.dest)

    def test_fixture_shape(self):
        (self.dest/'tests.json').write_text('[{"input":["x"],"expected":[]}]')
        with self.assertRaises(ValueError):
            validate.validate(self.dest)

    def test_owner_and_version_check(self):
        def git(*args):
            return subprocess.check_output(['git','-c','user.name=Test','-c','user.email=test@example.org',*args],cwd=self.root)
        def commit():
            git('add','.')
            git('commit','-qm','fixture')
            return git('rev-parse','HEAD').decode().strip()
        def check(base,author):
            return subprocess.run(['python3','-I',str(Path(__file__).resolve().parent/'validate.py'),'--base',base,'--author',str(author)],cwd=self.root,capture_output=True).returncode
        git('init','-q')
        (self.root/'owners.json').write_text('{"example":42}')
        base=commit()
        self.manifest.write_text(self.manifest.read_text().replace('version = "1.0.0"','version = "1.0.1"'))
        next_base=commit()
        self.assertEqual(check(base,42),0)
        self.assertNotEqual(check(base,43),0)
        (self.dest/'README.md').write_text('Edit without version bump')
        commit()
        self.assertNotEqual(check(next_base,42),0)
