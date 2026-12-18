# <img src="../../artwork/plaques/diff-tour/heading.png" alt="/diff-tour" height="244">

Walks you through a change you didn't write but must review and take responsibility for. It
produces an HTML report that narrates the diff as a tour: chapters in a reading order that
builds understanding, prose for every hunk, and a mark saying how carefully each hunk
deserves to be read, and why: what the code decides, or where it's built against your taste.

<a href="../../artwork/screenshots/diff-tour-page-diffs.png"><img src="../../artwork/screenshots/diff-tour-page-diffs.png" alt="A diff tour page" width="640"></a>

## How to use

Say "tour this branch", "walk me through this PR" or run `/diff-tour main..HEAD`. Open the
report and pick how to read it: Deep dive, Review, or Triage when time is short. Read the
chapters in order, and spend your attention where the marks say a mistake would hurt or the
code would cost you later. It explains the change; judging it stays with you.

## Install

```bash
npx skills add triskweline/skills --global --skill \
  diff-tour \
  code-like-me
```

Drop `--global` to install into the current project instead of your user account. The
other skills in the command are recommended companions, see below.

## Recommended companion skills

This skill works best with the following companions:

- [`/code-like-me`](../code-like-me): the tour flags where code is built against the maintainer's taste; replace it with your own taste, or leave it out.

You can leave any of them out of the install command. Without one, the agent uses a skill
of yours that fills the same role, your own agent instructions (like an `AGENTS.md`), or
its own judgement.
