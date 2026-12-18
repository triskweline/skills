# <img src="../../artwork/plaques/code-like-me/heading.png" alt="/code-like-me" height="244">

The maintainer's taste in how code is built: how modules serve their callers, where code
lives, when to share or keep apart, how code fails, how it's named and tested. They are
weighed with judgement, never applied as hard rules. Mostly mainstream, with a few strong
stances: installing it means adopting them.

## How to use

The agent loads it before designing a non-trivial change, so the code fits this taste from
the start, and when it reviews code, e.g. "review this like I would": it fixes what you'd
clearly want and lists the rest. Ask for comments only, e.g. on a colleague's merge request,
and it changes nothing. `/build-alone`, `/trim-code`, `/self-review` and `/diff-tour` use it
too. To use your own taste instead, copy the skill and write down your
own principles, or leave it out.

## Install

```bash
npx skills add triskweline/skills --global --skill code-like-me
```

Drop `--global` to install into the current project instead of your user account.
