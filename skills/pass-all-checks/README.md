# <img src="../../artwork/plaques/pass-all-checks/heading.png" alt="/pass-all-checks" height="244">

Confirms a change hasn't broken anything by running every check the project has. It finds
all test runners and linters from the CI config and docs, so none is forgotten, runs them by
the fastest route, and fixes the failures.

## How to use

Use it after a non-trivial change, or say "run all the tests" or "check that nothing is
broken". It's the slow, exhaustive check across the whole codebase.

## Install

```bash
npx skills add triskweline/skills --global --skill pass-all-checks
```

Drop `--global` to install into the current project instead of your user account.
