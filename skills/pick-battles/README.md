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
npx skills add triskweline/skills --global --skill pick-battles \
  slow-down
```

The first name is the skill itself, the rest are the skills it uses for single steps. They
are optional: leave any of them out and the agent tells you in one line what's missing and
what it does instead. Drop `--global` to install into the current project instead of your
user account.
