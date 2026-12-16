# <img src="../../artwork/plaques/diff-tour/heading.png" alt="/diff-tour" height="244">

Walks you through a change you didn't write but must review and take responsibility for. It
produces an HTML report that narrates the diff as a tour: chapters in a reading order that
builds understanding, prose for every hunk, and a mark saying how carefully each hunk
deserves to be read.

## How to use

Say "tour this branch", "walk me through this PR" or run `/diff-tour main..HEAD`. Open the
report, read the chapters in order, and spend your attention where the marks say a mistake
would hurt. It explains the change; judging it stays with you.

## Install

```bash
npx skills add triskweline/skills --global --skill diff-tour
```

Drop `--global` to install into the current project instead of your user account.
