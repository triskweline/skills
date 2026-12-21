#!/usr/bin/env python3
"""Tests for bin/trim-run.py. Run from the skill directory: python3 tests/test_trim_run.py"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(SKILL, 'bin', 'trim-run.py')


def sh(cwd, *cmd):
    return subprocess.run(list(cmd), cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(text)


def read(path):
    with open(path) as f:
        return f.read()


class TrimRun(unittest.TestCase):

    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix='trim-run-test-')
        self.addCleanup(shutil.rmtree, self.repo)
        for args in (('init', '-q'), ('config', 'user.email', 't@example.com'),
                     ('config', 'user.name', 'T'), ('config', 'commit.gpgsign', 'false')):
            sh(self.repo, 'git', *args)
        write(os.path.join(self.repo, '.gitignore'), '/tmp/\n')
        write(os.path.join(self.repo, 'app', 'flight.rb'), 'def late?\n  delay > 0\nend\n')
        write(os.path.join(self.repo, 'lib', 'report.rb'), 'one\ntwo\nthree\n')
        sh(self.repo, 'git', 'add', '-A')
        sh(self.repo, 'git', 'commit', '-q', '-m', 'base')

    def trim(self, *args, cwd=None, ok=True):
        r = sh(cwd or self.repo, sys.executable, SCRIPT, *args)
        if ok:
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def path(self, name):
        return os.path.join(self.repo, name)

    def init(self, *extra):
        return self.trim('init', 'delay-notices', *extra).stdout.strip().splitlines()[-1]

    def test_init_puts_the_run_in_ignored_tmp_and_writes_the_diff_with_new_files(self):
        write(self.path('app/notice.rb'), 'class Notice; end\n')  # new, never added
        run = self.init('--base', 'HEAD')
        self.assertTrue(run.startswith(os.path.realpath(self.path('tmp/trim-code'))) or
                        run.startswith(self.path('tmp/trim-code')), run)
        self.assertTrue(os.path.isfile(os.path.join(run, 'start')))
        self.assertIn('app/notice.rb', read(os.path.join(run, 'diff.patch')))
        self.assertEqual(sh(self.repo, 'git', 'diff', '--cached', '--name-only').stdout, '')

    def test_a_second_run_with_the_same_slug_gets_a_suffix(self):
        first, second = self.init(), self.init()
        self.assertEqual(second, first + '-2')

    def test_without_an_ignored_tmp_the_run_goes_to_the_system_tmp(self):
        write(self.path('.gitignore'), '')
        run = self.init()
        self.addCleanup(shutil.rmtree, run)
        self.assertTrue(run.startswith('/tmp/trim-code/' + os.path.basename(self.repo) + '-'), run)

    def test_undo_from_a_subdirectory_reverses_files_outside_it_and_new_files(self):
        run = self.init()
        self.trim('before', run, 'R7')
        write(self.path('app/flight.rb'), 'def late?\n  delay > 5\nend\n')
        write(self.path('lib/late.rb'), 'LATE = 5\n')
        patch = self.trim('after', run, 'R7', 'late-threshold').stdout.strip()
        self.assertTrue(patch.endswith('R7-late-threshold.patch'))
        self.trim('undo', run, 'R7', cwd=self.path('lib'))
        self.assertEqual(read(self.path('app/flight.rb')), 'def late?\n  delay > 0\nend\n')
        self.assertFalse(os.path.exists(self.path('lib/late.rb')))
        self.assertIn('R7: undone', self.trim('status', run).stdout)

    def test_the_humans_staged_changes_stay_alone(self):
        write(self.path('lib/report.rb'), 'one\ntwo\nthree\nfour\n')
        sh(self.repo, 'git', 'add', 'lib/report.rb')
        staged = sh(self.repo, 'git', 'diff', '--cached').stdout
        run = self.init()
        self.trim('before', run, 'R1')
        write(self.path('app/flight.rb'), 'def late?\n  delay.positive?\nend\n')
        self.trim('after', run, 'R1', 'positive')
        self.trim('undo', run, 'R1')
        self.assertEqual(sh(self.repo, 'git', 'diff', '--cached').stdout, staged)
        self.assertEqual(read(self.path('lib/report.rb')), 'one\ntwo\nthree\nfour\n')

    def test_undo_of_an_idea_in_progress(self):
        run = self.init()
        self.trim('before', run, 'R2')
        write(self.path('lib/report.rb'), 'one\n')
        write(self.path('lib/half.rb'), 'x\n')
        self.assertIn('R2: in progress', self.trim('status', run).stdout)
        self.trim('undo', run, 'R2')
        self.assertEqual(read(self.path('lib/report.rb')), 'one\ntwo\nthree\n')
        self.assertFalse(os.path.exists(self.path('lib/half.rb')))

    def test_check_and_undo_when_a_later_idea_touched_the_same_lines(self):
        run = self.init()
        self.trim('before', run, 'R3')
        write(self.path('lib/report.rb'), 'one\nTWO\nthree\n')
        self.trim('after', run, 'R3', 'shout')
        self.trim('before', run, 'R4')
        write(self.path('lib/report.rb'), 'one\nTWO!\nthree\n')
        self.trim('after', run, 'R4', 'exclaim')
        check = self.trim('check', run, ok=False)
        self.assertEqual(check.returncode, 1)
        self.assertIn('R3: cannot be undone on its own: undo R4 first', check.stdout)
        self.assertIn('R4: can be undone on its own', check.stdout)
        undo = self.trim('undo', run, 'R3', ok=False)
        self.assertEqual(undo.returncode, 1, undo.stdout + undo.stderr)
        self.assertIn('conflict: lib/report.rb', undo.stdout)
        self.assertIn('<<<<<<<', read(self.path('lib/report.rb')))

    def test_undo_of_an_idea_that_changed_nothing(self):
        run = self.init()
        self.trim('before', run, 'R5')
        self.assertIn('R5: undone, it had changed nothing', self.trim('undo', run, 'R5').stdout)
        self.assertIn('R5: undone', self.trim('status', run).stdout)

    def test_check_names_only_the_ideas_really_in_the_way(self):
        run = self.init()
        self.trim('before', run, 'R3')
        write(self.path('lib/report.rb'), 'one\nTWO\nthree\n')
        self.trim('after', run, 'R3', 'shout')
        self.trim('before', run, 'R4')
        write(self.path('lib/report.rb'), 'one\nTWO!\nthree\n')
        self.trim('after', run, 'R4', 'exclaim')
        self.trim('before', run, 'R5')
        write(self.path('app/flight.rb'), 'def late?\n  delay > 5\nend\n')  # another file
        self.trim('after', run, 'R5', 'threshold')
        check = self.trim('check', run, ok=False)
        self.assertIn('R3: cannot be undone on its own: undo R4 first\n', check.stdout)

    def test_check_names_work_outside_the_run_and_leaves_the_index_alone(self):
        run = self.init()
        self.trim('before', run, 'R3')
        write(self.path('lib/report.rb'), 'one\nTWO\nthree\n')
        self.trim('after', run, 'R3', 'shout')
        write(self.path('lib/report.rb'), 'one\nTWO, fixed in review\nthree\n')  # no idea of the run
        sh(self.repo, 'git', 'add', 'lib/report.rb')
        staged = sh(self.repo, 'git', 'diff', '--cached').stdout
        check = self.trim('check', run, ok=False)
        self.assertIn('R3: cannot be undone on its own: later work outside this run touched its lines',
                      check.stdout)
        self.assertEqual(sh(self.repo, 'git', 'diff', '--cached').stdout, staged)
        self.assertEqual(read(self.path('lib/report.rb')), 'one\nTWO, fixed in review\nthree\n')
        self.assertFalse(os.path.exists(os.path.join(run, 'check-index')))

    def test_status_without_a_run_lists_the_runs(self):
        run = self.init()
        self.assertIn(run, self.trim('status').stdout)

    def test_after_needs_a_before(self):
        run = self.init()
        r = self.trim('after', run, 'R9', 'x', ok=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('no before snapshot', r.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
