# <img src="../../artwork/plaques/agree-on-everything/heading.png" alt="/agree-on-everything" height="244">

Turns a requirement whose approach is settled into a plan an agent can execute without
further questions. It walks through the future implementation, finds every decision, edge
case and blocker, and settles each one with you before any code is written.

## How to use

Say "let's plan this" or "let's agree on everything" once you know the approach. It goes
through the decisions with you one at a time and ends with a detailed implementation plan
with no open questions, e.g. as input for `/build-alone`.

## Install

```bash
npx skills add triskweline/skills --global --skill agree-on-everything \
  challenge-requirements \
  pick-battles \
  code-like-me
```

The first name is the skill itself, the rest are the skills it uses for single steps. They
are optional: leave any of them out and the agent tells you in one line what's missing and
what it does instead. `code-like-me` holds the maintainer's opinionated taste in code
design; you may replace it with your own. Drop `--global` to install into the current
project instead of your user account.
