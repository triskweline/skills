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
npx skills add triskweline/skills --global --skill build-alone \
  agree-on-everything \
  challenge-requirements \
  work-in-branch \
  code-like-me \
  trim-code \
  pass-all-checks \
  self-review
```

The first name is the skill itself, the rest are the skills it uses for single steps. They
are optional: leave any of them out and the agent tells you in one line what's missing and
what it does instead. `code-like-me` holds the maintainer's opinionated taste in code design;
you may replace it with your own. Drop `--global` to install into the current project
instead of your user account.
