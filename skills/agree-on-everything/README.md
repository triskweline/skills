# <img src="../../artwork/plaques/agree-on-everything/heading.png" alt="/agree-on-everything" height="244">

Turns a requirement whose approach is settled into a plan an agent can execute without
further questions. It walks through the future implementation, finds every decision, edge
case and blocker, and settles each one with you before any code is written.

<a href="../../artwork/screenshots/decision-series.png"><img src="../../artwork/screenshots/decision-series.png" alt="Going through decisions one at a time" width="640"></a>

## How to use

Say "let's plan this" or "let's agree on everything" once you know the approach. It goes
through the decisions with you one at a time and ends with a detailed implementation plan
with no open questions, e.g. as input for `/build-alone`.

## Install

```bash
npx skills add triskweline/skills --global --skill \
  agree-on-everything \
  challenge-requirements \
  pick-battles \
  code-like-me
```

Drop `--global` to install into the current project instead of your user account. The
other skills in the command are recommended companions, see below.

## Recommended companion skills

This skill works best with the following companions:

- [`/challenge-requirements`](../challenge-requirements): finds the requirement details that cost far more than they give, and puts them first.
- [`/pick-battles`](../pick-battles): cuts a long list of decisions down to the ones that most need you, if you ask.
- [`/code-like-me`](../code-like-me): makes its recommendations on code design follow the maintainer's taste; replace it with your own taste, or leave it out.

You can leave any of them out of the install command. Without one, the agent uses a skill
of yours that fills the same role, your own agent instructions (like an `AGENTS.md`), or
its own judgement.
