# <img src="../../artwork/plaques/build-alone/heading.png" alt="/build-alone" height="244">

Carries a set of requirements all the way to a tested, self-reviewed implementation that's
ready to hand back. It settles open questions with you before it starts, then works on its
own and interrupts you only for true showstoppers.

## How to use

Give it a ticket or requirements and say "build this on your own", or run `/build-alone`.
At the start it asks everything it needs, including how far it may simplify the code on its
own. Then it branches, implements, tests, trims and reviews, and hands back the result with
anything you still need to decide.

## Install

```bash
npx skills add triskweline/skills --global --skill \
  build-alone \
  agree-on-everything \
  challenge-requirements \
  work-in-branch \
  code-like-me \
  trim-code \
  pass-all-checks \
  self-review
```

Drop `--global` to install into the current project instead of your user account. The
other skills in the command are recommended companions, see below.

## Recommended companion skills

This skill works best with the following companions:

- [`/agree-on-everything`](../agree-on-everything): settles every open question with you before the autonomous run starts.
- [`/challenge-requirements`](../challenge-requirements): questions requirement details that cost far more than they give, while you are still there.
- [`/work-in-branch`](../work-in-branch): keeps the work on a properly named feature branch.
- [`/code-like-me`](../code-like-me): shapes the design by the maintainer's taste in code; replace it with your own taste, or leave it out.
- [`/trim-code`](../trim-code): simplifies the working change before you review it.
- [`/pass-all-checks`](../pass-all-checks): runs every test and linter at the end and fixes the failures.
- [`/self-review`](../self-review): has a fresh sub-agent review the change, and folds in what's valid.

You can leave any of them out of the install command. Without one, the agent uses a skill
of yours that fills the same role, your own agent instructions (like an `AGENTS.md`), or
its own judgement.
