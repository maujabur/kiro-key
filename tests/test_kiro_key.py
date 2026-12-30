import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "kiro-key"
FAKE_CLI = """#!/usr/bin/env python3
import os, sys
key = os.environ.get('KIRO_API_KEY')
if sys.argv[1:] == ['chat', '--v2', '--no-interactive', '/usage']:
    used = {'ksk_EXAMPLE_A': '75.50', 'ksk_EXAMPLE_B': '10.25', 'ksk_EMPTY': '100.00'}.get(key)
    if used is None:
        print('secret diagnostic ' + str(key), file=sys.stderr)
        sys.exit(3)
    print('Estimated Usage | resets on 2099-01-01 | KIRO POWER')
    print(f'Credits ({used} of 100 covered in plan), 10.0%')
else:
    # Report only a fictitious account label, never its key.
    print('LAUNCH', {'ksk_EXAMPLE_A': 'A', 'ksk_EXAMPLE_B': 'B'}.get(key))
    print('ARGS', ' '.join(sys.argv[1:]))
    print('CWD', os.getcwd())
"""

class KiroKeyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        cli = self.root / 'kiro-cli'
        cli.write_text(FAKE_CLI, encoding='utf-8')
        cli.chmod(0o700)
        self.keys = self.root / 'keys.txt'
        self.write_keys('alpha ksk_EXAMPLE_A\nbeta ksk_EXAMPLE_B\n')
        self.env = dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ['PATH'],
                        KIRO_KEYS_FILE=str(self.keys), KIRO_API_KEY='ksk_PARENT')

    def write_keys(self, content):
        self.keys.write_text(content, encoding='utf-8')
        self.keys.chmod(0o600)

    def call(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], env=self.env,
                              cwd=self.root, text=True, capture_output=True, timeout=10)

    def test_list(self):
        r = self.call('list')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLess(r.stdout.index('beta'), r.stdout.index('alpha'))
        self.assertIn('89.75', r.stdout)
        self.assertNotIn('ksk_', r.stdout + r.stderr)

    def test_dry_run(self):
        r = self.call('--dry-run')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('Selecionada: beta', r.stderr)
        self.assertNotIn('LAUNCH', r.stdout)

    def test_launch(self):
        r = self.call('--', 'chat', '--resume')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('LAUNCH B', r.stdout)
        self.assertIn('ARGS chat --resume', r.stdout)
        self.assertIn('CWD ' + str(self.root), r.stdout)
        self.assertEqual(self.env['KIRO_API_KEY'], 'ksk_PARENT')

    def test_manual(self):
        r = self.call('run', 'alpha', '--', 'chat')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('LAUNCH A', r.stdout)
        self.assertNotIn('DISPONÍVEIS', r.stdout)

    def test_partial_failure(self):
        self.write_keys('bad ksk_BAD\nbeta ksk_EXAMPLE_B\n')
        r = self.call('--dry-run')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('Selecionada: beta', r.stderr)
        self.assertIn('sucesso', r.stderr)
        self.assertNotIn('ksk_BAD', r.stdout + r.stderr)
        self.assertNotEqual(self.call('list').returncode, 0)

    def test_exhausted(self):
        self.write_keys('empty ksk_EMPTY\n')
        r = self.call()
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn('LAUNCH', r.stdout)

    def test_all_fail(self):
        self.write_keys('bad ksk_BAD\n')
        r = self.call()
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn('LAUNCH', r.stdout)
        self.assertNotIn('ksk_BAD', r.stdout + r.stderr)

    def test_raw_keys_and_alternate_file(self):
        other = self.root / 'other.txt'
        other.write_text('# comment\n\nksk_EXAMPLE_A\nksk_EXAMPLE_B\n')
        other.chmod(0o600)
        r = self.call('-f', str(other), '--dry-run')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('Selecionada: chave-04', r.stderr)

    def test_permissions(self):
        self.keys.chmod(0o644)
        r = self.call('list')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('chmod 600', r.stderr)

    def test_duplicates(self):
        self.write_keys('alpha ksk_EXAMPLE_A\nbeta ksk_EXAMPLE_A\n')
        r = self.call('list')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('duplicada', r.stderr)
        self.assertNotIn('ksk_', r.stdout + r.stderr)

if __name__ == '__main__':
    unittest.main()
