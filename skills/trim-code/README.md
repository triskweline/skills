# <img src="../../artwork/plaques/trim-code/heading.png" alt="/trim-code" height="244">

Makes a working change simpler, with fewer concepts for a reader to understand. Above all, it
finds what the change builds a second time next to existing code, and gets it back to one
source of truth. What keeps the behavior it applies on its own; what you'd most likely want
it applies too, each with a clean undo; the rest it brings to you as a short list of
decisions.

<a href="../../artwork/screenshots/trim-code-report.png"><img src="../../artwork/screenshots/trim-code-report.png" alt="A trim-code report" width="640"></a>

## How to use

Run `/trim-code` once a change works, e.g. after an agent implemented a feature, or say
"trim this", "slim it down". Add `safe` to keep all behavior, or `aggressive` to let it
settle more decisions on reasoned assumptions. You get a report of what it simplified and
what's left to decide, and reply with codes like `apply R9` or `undo R3`.

## Install

```bash
npx skills add triskweline/skills --global --skill \
  trim-code \
  code-like-me
```

Drop `--global` to install into the current project instead of your user account. The
other skills in the command are recommended companions, see below.

## Recommended companion skills

This skill works best with the following companions:

- [`/code-like-me`](../code-like-me): decides which simplifications to apply by the maintainer's taste in code; replace it with your own taste, or leave it out.

You can leave any of them out of the install command. Without one, the agent uses a skill
of yours that fills the same role, your own agent instructions (like an `AGENTS.md`), or
its own judgement.
