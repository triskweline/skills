# <img src="../../artwork/plaques/self-review/heading.png" alt="/self-review" height="244">

Gets an independent second opinion on code the agent just wrote: a fresh sub-agent reviews
it against the requirements for correctness, simplicity, regressions and missing tests, and
the valid findings are folded back in.

## How to use

Use it after implementing a change and before handing it over, or say "review your work".
The agent applies what's clearly right on its own, and brings you only the findings that are
truly hard to decide.

## Install

```bash
npx skills add triskweline/skills --global --skill self-review \
  code-like-me
```

The first name is the skill itself, the rest are the skills it uses for single steps. They
are optional: leave any of them out and the agent tells you in one line what's missing and
what it does instead. `code-like-me` holds the maintainer's opinionated taste in code
design, which the review judges by; you may replace it with your own. Drop `--global` to
install into the current project instead of your user account.
