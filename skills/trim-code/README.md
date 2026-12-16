# <img src="../../artwork/plaques/trim-code/heading.png" alt="/trim-code" height="244">

Makes a working change simpler, with fewer concepts for a reader to understand. Above all, it
finds what the change builds a second time next to existing code, and gets it back to one
source of truth. What keeps the behavior it applies on its own; what you'd most likely want
it applies too, each with a clean undo; the rest it brings to you as a short list of
decisions.

## How to use

Run `/trim-code` once a change works, e.g. after an agent implemented a feature, or say
"trim this", "slim it down". Add `safe` to keep all behavior, or `aggressive` to let it
settle more decisions on reasoned assumptions. You get a report of what it simplified and
what's left to decide, and reply with codes like `apply R9` or `undo R3`.

## Install

```bash
npx skills add triskweline/skills --global --skill trim-code \
  code-like-me
```

The first name is the skill itself, the rest are the skills it uses for single steps. They
are optional: leave any of them out and the agent tells you in one line what's missing and
what it does instead. `code-like-me` holds the maintainer's opinionated taste in code
design; you may replace it with your own. Drop `--global` to install into the current
project instead of your user account.
