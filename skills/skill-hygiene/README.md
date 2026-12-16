# <img src="../../artwork/plaques/skill-hygiene/heading.png" alt="/skill-hygiene" height="244">

Keeps skills, `AGENTS.md` and similar instruction files coherent and lean as they grow
through many edits: ideas stay in one place, rules state their purpose, terms stay
consistent, and nothing contradicts itself.

## How to use

Load it before a non-trivial edit to such a file, so its guidelines shape the edit. After a
larger edit, ask it to "streamline" or "tidy up" the files: a fresh sub-agent reviews them,
it applies what keeps the agents' behavior intact, and brings you only the decisions that
would change it.

## Install

```bash
npx skills add triskweline/skills --global --skill skill-hygiene
```

Drop `--global` to install into the current project instead of your user account.
