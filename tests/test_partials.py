#!/usr/bin/env python3
"""Check that partial regions in skills match their sources.

    python3 tests/test_partials.py

A region is the text of partials/<name>.md, embedded in a SKILL.md between
`<!-- #region <name> -->` and `<!-- #endregion -->` (see "Partials" in
AGENTS.md). This fails when a region differs from its source, names a partial
that does not exist, or has broken markers, and when a partial uses a heading
level other than ####, which would clash with the headings of the skill around it.

Standard library only, like everything else here.
"""

import importlib.machinery
import importlib.util
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, 'bin', 'sync-partials')

loader = importlib.machinery.SourceFileLoader('sync_partials', SCRIPT)
spec = importlib.util.spec_from_loader('sync_partials', loader)
sync = importlib.util.module_from_spec(spec)
loader.exec_module(sync)

HEADING = re.compile(r'^(#{1,6})\s')


class Partials(unittest.TestCase):

    def test_regions_match_their_partials(self):
        for path in sync.skill_files():
            with open(path, encoding='utf-8') as f:
                text = f.read()
            new, problems = sync.synced(text)
            rel = os.path.relpath(path, ROOT)
            self.assertEqual(problems, [], rel)
            self.assertTrue(new == text,
                            '%s: a region differs from its partial. Edit the partial in '
                            'partials/, not the region, then run bin/sync-partials.' % rel)

    def test_missing_end_marker_swallows_nothing(self):
        name = sync.partial_names()[0]
        text = ('<!-- #region %s -->\nown prose\n\n'
                '<!-- #region %s -->\nold\n<!-- #endregion -->\n' % (name, name))
        new, problems = sync.synced(text)
        self.assertIn('own prose', new)
        self.assertNotEqual(problems, [])

    def test_malformed_and_unknown_markers_are_reported(self):
        for text in ('<!--#region leans-->\nx\n<!--#endregion-->\n',
                     '<!-- #region no-such-partial -->\nx\n<!-- #endregion -->\n'):
            self.assertNotEqual(sync.synced(text)[1], [], text)

    def test_partials_use_no_heading_but_level_four(self):
        for name in sync.partial_names():
            in_fence = False
            for line in sync.partial_text(name).split('\n'):
                if line.lstrip().startswith('```'):
                    in_fence = not in_fence
                    continue
                match = HEADING.match(line)
                if match and not in_fence:
                    self.assertEqual(len(match.group(1)), 4,
                                     'partials/%s.md has a heading other than ####: %s'
                                     % (name, line))


if __name__ == '__main__':
    unittest.main(verbosity=2)
