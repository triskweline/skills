#!/usr/bin/env python3
"""Check that every skill has its plaques, and that the READMEs show them.

    python3 tests/test_plaques.py

The root README shows each skill as a small plaque, and each skill's README opens
with a large one (see artwork/README.md). A new or renamed skill without plaques,
or a plaque folder left behind by a rename, fails here.

Standard library only, like everything else here.
"""

import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, 'skills')
PLAQUES_DIR = os.path.join(ROOT, 'artwork', 'plaques')
INTEGRATE = os.path.join(ROOT, 'artwork', 'toolkit', 'integrate.py')


def skills():
    return sorted(name for name in os.listdir(SKILLS_DIR)
                  if os.path.isfile(os.path.join(SKILLS_DIR, name, 'SKILL.md')))


class Plaques(unittest.TestCase):

    def test_readmes_show_every_skills_plaques(self):
        result = subprocess.run([sys.executable, INTEGRATE, '--check'],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                universal_newlines=True)
        self.assertEqual(result.returncode, 0,
                         'Plaques are missing or not shown. Read artwork/README.md.\n'
                         + result.stdout)

    def test_every_plaque_folder_belongs_to_a_skill_and_keeps_its_art(self):
        for name in sorted(os.listdir(PLAQUES_DIR)):
            with self.subTest(plaque=name):
                self.assertIn(name, skills(), 'no skill of this name: renamed or removed?')
                for art in ('index-art.png', 'heading-art.png'):
                    self.assertTrue(os.path.isfile(os.path.join(PLAQUES_DIR, name, art)),
                                    'missing ' + art)


if __name__ == '__main__':
    unittest.main()
