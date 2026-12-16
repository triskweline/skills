# <img src="../../artwork/plaques/work-in-branch/heading.png" alt="/work-in-branch" height="244">

Makes sure work lands on a properly named feature branch instead of a protected branch like
`main`, following the repo's naming convention.

## How to use

Use it before starting a non-trivial task, or let other skills like `/build-alone` call it.
If you're on a protected branch, it creates and switches to a feature branch for you.

## Install

```bash
npx skills add triskweline/skills --global --skill work-in-branch
```

Drop `--global` to install into the current project instead of your user account.
