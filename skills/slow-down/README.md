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
npx skills add triskweline/skills --global --skill slow-down \
  pick-battles
```

The first name is the skill itself, the rest are the skills it uses for single steps. They
are optional: leave any of them out and the agent tells you in one line what's missing and
what it does instead. Drop `--global` to install into the current project instead of your
user account.
