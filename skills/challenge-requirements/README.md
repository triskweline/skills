# <img src="../../artwork/plaques/challenge-requirements/heading.png" alt="/challenge-requirements" height="244">

Pushes back on the few requirement details that would do the customer a disservice, before
anything is built:

- They cost far more in code than they give, often because of a wrong memory of how the
  application works.
- They work against what the change is for, e.g. new required fields in a form that was meant
  to get shorter.
- They break a promise your application makes to its users.

It puts each one to you with the evidence, the alternatives, and what giving it up would unlock.

## How to use

Run it on a ticket or requirements before implementing, e.g. "challenge these requirements"
or "what in this ticket is expensive". You decide each detail with it, and get questions to
send back to the customer where only they can answer.

## Install

```bash
npx skills add triskweline/skills --global --skill challenge-requirements
```

Drop `--global` to install into the current project instead of your user account.
