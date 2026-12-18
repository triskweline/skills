# <img src="../../artwork/plaques/self-review/heading.png" alt="/self-review" height="244">

Gets an independent second opinion on code the agent just wrote: a fresh sub-agent reviews
it against the requirements for correctness, simplicity, regressions and missing tests, and
the valid findings are folded back in.

## How to use

Use it after implementing a change and before handing it over, or say "review your work".
The agent applies what's clearly right on its own, and brings you only the findings that are
truly hard to decide.

## Install

```bash
npx skills add triskweline/skills --global --skill \
  self-review \
  code-like-me
```

Drop `--global` to install into the current project instead of your user account. The
other skills in the command are recommended companions, see below.

## Recommended companion skills

This skill works best with the following companions:

- [`/code-like-me`](../code-like-me): the review judges the design by the maintainer's taste in code; replace it with your own taste, or leave it out.

You can leave any of them out of the install command. Without one, the agent uses a skill
of yours that fills the same role, your own agent instructions (like an `AGENTS.md`), or
its own judgement.
