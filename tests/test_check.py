import subprocess
import sys
import unittest

from nsec3param_rr_check.cli import check_bytes, main
from tests.cases import CASES
from tests.tree import entry_action

CLEAN = 'hash-algorithm: 1\nflags: 0\niterations: 0\nsalt-octets: 0\n'
FAILING = 'hash-algorithm: 1\nflags: 0\niterations: 1\nsalt-octets: 0\nerror extra-iterations\n'


class Buffer:
    def __init__(self):
        self.text = ''

    def write(self, text):
        self.text += text


class Entry:
    name = '.git'

    def __init__(self, symlink):
        self.symlink = symlink

    def is_symlink(self):
        return self.symlink

    def is_dir(self, follow_symlinks=False):
        return not self.symlink


class CheckTests(unittest.TestCase):
    def run_cli(self, args, module='nsec3param_rr_check', env=None):
        return subprocess.run([sys.executable, '-B', '-m', module] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)

    def assert_result(self, result, code, stdout, stderr=''):
        self.assertEqual((result.returncode, result.stdout, result.stderr), (code, stdout.encode(), stderr.encode()))

    def test_file_cases(self):
        for name, code, stdout, stderr in CASES:
            with self.subTest(name=name):
                self.assert_result(self.run_cli(['samples/cases/' + name + '.txt']), code, stdout, stderr)

    def test_in_memory_cases(self):
        cases = [
            ('too-large', b'A' * 2049, 1, 'error too-large\n'),
            ('exact-cap', b'A' * 2048, 1, 'error bad-type\n'),
            ('nul-byte', b'1 0 0 -' + bytes([0, 10]), 1, 'error bad-encoding\n'),
            ('bad-utf8', bytes([255, 10]), 1, 'error bad-encoding\n'),
            ('vt-glued', b'1' + bytes([11]) + b'0 0 -\n', 1, 'error bad-hash-alg\n'),
            ('crlf', b'1 0 0 -\r\n', 0, CLEAN),
            ('lone-cr', b'1 0 0 -\r', 0, CLEAN),
            ('mid-cr', b'1 0\r0 -\n', 1, 'error extra-line\n'),
        ]
        for name, data, code, output in cases:
            with self.subTest(name=name):
                self.assertEqual(check_bytes(data), (code, output))

    def test_cli_cases(self):
        for name, args, env in [('help-long', ['--help'], {'COLUMNS': '40'}), ('help-long', ['--help'], {'COLUMNS': '80'}), ('help-short', ['-h'], None)]:
            with self.subTest(name=name, env=env):
                self.assert_result(self.run_cli(args, env=env), 0, 'usage: nsec3param-rr-check <file>\n')
        for name, args in [('usage-none', []), ('usage-two', ['a', 'b']), ('usage-unknown', ['--unknown']), ('usage-empty', ['']), ('usage-dash', ['-']), ('usage-newline', ['a\nb']), ('usage-cr', ['a\rb'])]:
            with self.subTest(name=name):
                self.assert_result(self.run_cli(args), 2, '', 'nsec3param-rr-check: usage error\n')
        stdout, stderr = Buffer(), Buffer()
        old_out, old_err = sys.stdout, sys.stderr
        try:
            sys.stdout, sys.stderr = stdout, stderr
            status = main(['a\0b'])
        finally:
            sys.stdout, sys.stderr = old_out, old_err
        with self.subTest(name='usage-nul'):
            self.assertEqual((status, stdout.text, stderr.text), (2, '', 'nsec3param-rr-check: usage error\n'))
        for name, path in [('unreadable-missing', 'samples/does-not-exist'), ('unreadable-dir', 'samples')]:
            with self.subTest(name=name):
                self.assert_result(self.run_cli([path]), 2, '', 'nsec3param-rr-check: unreadable\n')

    def test_modules(self):
        for module in ('nsec3param_rr_check', 'nsec3param_rr_check.cli'):
            for name, path, code, output in [('module-clean', 'samples/clean.txt', 0, CLEAN), ('module-failing', 'samples/failing.txt', 1, FAILING)]:
                with self.subTest(name=name, module=module):
                    self.assert_result(self.run_cli([path], module), code, output)

    def test_walk(self):
        with self.subTest(name='walk-git-dir'):
            self.assertEqual(entry_action(Entry(False)), 'skip')
        with self.subTest(name='walk-git-symlink'):
            self.assertEqual(entry_action(Entry(True)), 'fail')


if __name__ == '__main__':
    unittest.main()
