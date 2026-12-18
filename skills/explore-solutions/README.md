# <img src="../../artwork/plaques/explore-solutions/heading.png" alt="/explore-solutions" height="244">

Explores the solution space for a requirement before any planning: it looks at what the
codebase already has, generates genuinely different approaches, and compares their
trade-offs from a bird's-eye view. It ends with a primary candidate and its fallbacks, not a
plan.

## How to use

Ask for it explicitly, e.g. "explore solutions for this ticket", when the approach is still
open. It's a heavy, multi-turn session: you keep or reject approaches until a candidate
remains, which you can then plan with `/agree-on-everything`.

## Install

```bash
npx skills add triskweline/skills --global --skill \
  explore-solutions \
  code-like-me
```

Drop `--global` to install into the current project instead of your user account. The
other skills in the command are recommended companions, see below.

## Recommended companion skills

This skill works best with the following companions:

- [`/code-like-me`](../code-like-me): weighs the approaches by the maintainer's taste in code; replace it with your own taste, or leave it out.

You can leave any of them out of the install command. Without one, the agent uses a skill
of yours that fills the same role, your own agent instructions (like an `AGENTS.md`), or
its own judgement.
