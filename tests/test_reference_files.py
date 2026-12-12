#!/usr/bin/env python3
"""Check that every references/ file a SKILL.md names exists.

    python3 tests/test_reference_files.py

A skill keeps text it needs only at one step in its references/ folder and points to
the file at that step (see CLAUDE.md). A pointer to a file that was renamed or never
written fails silently when the skill runs, so it fails here instead.

Standard library only, like everything else here.
"""

import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, 'skills')

REFERENCE = re.compile(r'references/[A-Za-z0-9_.-]+\.md')


def skills():
    for name in sorted(os.listdir(SKILLS_DIR)):
        path = os.path.join(SKILLS_DIR, name, 'SKILL.md')
        if os.path.isfile(path):
            yield name, path


class ReferenceFiles(unittest.TestCase):

    def test_named_references_exist(self):
        for name, path in skills():
            with open(path, encoding='utf-8') as f:
                text = f.read()
            for ref in sorted(set(REFERENCE.findall(text))):
                self.assertTrue(
                    os.path.isfile(os.path.join(SKILLS_DIR, name, ref)),
                    'skills/%s/SKILL.md names %s, which does not exist' % (name, ref))


if __name__ == '__main__':
    unittest.main(verbosity=2)
