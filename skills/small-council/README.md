# <img src="../../artwork/plaques/small-council/heading.png" alt="/small-council" height="244">

Gets two independent opinions on a question before you settle it: two fresh sub-agents, on
different models where possible, weigh in, and the agent reconciles their views with its
own.

## How to use

Type `/small-council` or say "ask a pair of sub-agents to weigh in" on a decision or a
draft. You get where the three agree, where they differ and who the agent thinks is right,
and its view now.

## Install

```bash
npx skills add triskweline/skills --global --skill small-council
```

Drop `--global` to install into the current project instead of your user account.
