# <img src="../../artwork/plaques/slow-down/heading.png" alt="/slow-down" height="244">

Slows down a conversation where the agent raised more questions or findings than you can
take in at once. It goes through them one at a time, each explained in plain language with
context, a few clear options and a recommendation.

## How to use

Say "slow down" or "one at a time" when the agent left you with several things to settle.
Answer each decision with a short code like `4B`, or in your own words; at the end you get a
record of everything decided.

## Install

```bash
npx skills add triskweline/skills --global --skill \
  slow-down \
  pick-battles
```

Drop `--global` to install into the current project instead of your user account. The
other skills in the command are recommended companions, see below.

## Recommended companion skills

This skill works best with the following companions:

- [`/pick-battles`](../pick-battles): cuts a long list down to the items that most need you, if you ask first.

You can leave any of them out of the install command. Without one, the agent uses a skill
of yours that fills the same role, your own agent instructions (like an `AGENTS.md`), or
its own judgement.
