# <img src="../../artwork/plaques/pick-battles/heading.png" alt="/pick-battles" height="244">

Cuts a long list of open questions and decisions down to the few where your input improves
the work the most. It says how the agent will handle the rest on its own, and leaves alone
what's outside the task you asked for.

## How to use

Say "let's pick our battles" or "what do you really need from me" when the agent hands you
too many questions. Confirm or correct the lists it shows you; then it goes through your
remaining decisions one at a time.

## Install

```bash
npx skills add triskweline/skills --global --skill \
  pick-battles \
  slow-down
```

Drop `--global` to install into the current project instead of your user account. The
other skills in the command are recommended companions, see below.

## Recommended companion skills

This skill works best with the following companions:

- [`/slow-down`](../slow-down): goes through the items you kept one at a time.

You can leave any of them out of the install command. Without one, the agent uses a skill
of yours that fills the same role, your own agent instructions (like an `AGENTS.md`), or
its own judgement.
