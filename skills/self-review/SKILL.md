---
name: self-review
description: Get an independent second opinion on the code you just wrote — an outside pass for correctness, simplicity, regressions, and missing tests that you're too close to the work to catch — and fold the valid feedback back in. Use after implementing a change and before handing it to the user, or whenever you want to double-check your own work before calling it done.
---

# Self review

Your task is to review a code change you just wrote, and improve your work with the review feedback.
The goal is to meaningfully improve the quality of code that was generated autonomously, reducing the burden on a human code review to find all faults.
Ideally, your review-improved change can be merged by a human with only a cursory manual review and little to no additional changes.

## Dependency check

<!-- #region dependency-check -->

This skill uses other skills from triskweline/skills, listed in the table below. Your harness may announce only some of the installed skills to you, so check which of them are installed by looking in its standard skill locations. A skill you do not find there is missing.

If all are available, say nothing about it and go on. For each missing skill, say in one line that it is missing and what you use instead: another skill you have that fills the role, guidance from the human's own agent instructions (e.g. a `CLAUDE.md` or `AGENTS.md`), or your own judgement. Then continue. Report each missing skill only once per conversation, even if this or another skill checks for it again. Where this skill's instructions name a missing skill, use your substitute for the rest of this run. Do not ask whether to install or what to substitute, and never install anything yourself.

<!-- #endregion -->

| Skill | Role in this skill |
| --- | --- |
| `/code-like-me` | Supplies the human's principles for code design, for judging the design. |

## Project-specific review rules

<!-- #region instructions-win -->

Guidance on how code is built from other sources adds to this skill's own and overrides it where the two conflict: what the human asked for, their own agent instructions or skills with their coding preferences, and the project's agent instructions (`AGENTS.md`, `CLAUDE.md` or similar) or linter rules.

<!-- #endregion -->

Some projects keep their own review guidance; many have none. Look for `REVIEW.md` and
`GITLAB-REVIEW.md` in the repo root, and for guidance on code review or on how code is built
in `AGENTS.md` or `CLAUDE.md`. If you find nothing, skip the rest of this section and use
the quality dimensions below as they are.

If you find rules, skip those about process (who reviews, how to label); only rules about
the code apply. Merge the remaining rules into the quality dimensions below before you brief
the sub-agent, so it receives one checklist without contradictions:

- A project rule that refines a dimension is added to that dimension, in the project's
  own words.
- A project rule that contradicts a dimension replaces the contradicted part. The project
  wins.
- A project rule that fits no dimension becomes a dimension of its own, named after its
  topic.

Shorten the defaults if the list gets long, never the project's rules. Tell the human in
one line which files you merged.

Load the `/code-like-me` skill unless you still have its full text in your context, and merge
its principles the same way, ranked below the project's rules: where they contradict each other, the project wins. Its guidance on how to weigh them
is for you, when you process the results.

## Tasking a sub-agent

Ask a **sub-agent** to review your work, briefing it with our requirements and the quality dimensions below (merged with project-specific rules, if there were any) only. Leave out technical details that you discovered during the implementation, to ensure that the sub-agent's review represents a true secondary opinion. Name the decisions the human already made: they are strongly held, so the reviewer reopens one only for a major new finding or issue.

By default, the sub-agent review focuses on the following quality dimensions:

- **Correctness:** Does the new code fulfill requirements?

<!-- #region basic-taste -->

- **Simplicity:** Is there a simpler or more concise way to do what the change does?
- **Modularity:** Is new code placed in the right modules (or classes)? Do changed modules still have good cohesion and few responsibilities? Where responsibilities got diluted, should a new module be extracted?
- **Don't Repeat Yourself (DRY):** Does every new piece of knowledge or business rule have a single, authoritative representation within the system? Is there existing code the change could reuse? Imagine the change and the existing code had been written together today: would they share more?
- **Readability:** Are new functions, variables and modules named self-descriptively? Is new control flow easy for a human to follow?
- **Canonicity:** Does the change follow established patterns in this project?

<!-- #endregion -->

- **Regressions:** Does the new code conflict or damage behavior that existed before the change?
- **Security:** Can users see or change what they shouldn't? Does untrusted input reach queries, HTML or shell commands unescaped?
- **Tests:** Did we add test coverage for the new or changed functionality?
- **Performance:** Does the new code make excessive database queries? Do we process large amounts of data in application code instead of pushing that work off to the database? Should heavy work be moved to an async background job?

For each dimension the sub-agent should return:

1. A list of findings or violations related to the dimension.
   Ideally, each finding is paired with a recommendation or alternative that would improve the quality of the code.
2. An overall status for the dimension: **clean**, **minor issues**, or **significant issues**. For anything other than clean, the findings must justify the status.

It is not the sub-agent's job to reconcile quality dimensions that are in tension with each other.
This is done by you (the main agent) after the sub-agent terminates, in the next step.

## Processing the review results

Understand, verify and judge all findings the sub-agent reports.
Reconcile findings with your own knowledge and opinions, weighed by the `/code-like-me` principles.

Sometimes quality dimensions are in tension with each other. For example:

- Code re-use (DRY dimension) can increase coupling between modules (Modularity dimension)
- Highly performant code (Performance dimension) is often convoluted (Simplicity dimension) and less readable (Readability dimension)

It is up to you to balance these goals and pick a trade-off.
Generally it's OK to accept some deviation in one dimension when it strongly serves another.

When you agree with a clear issue or obvious improvement, implement it directly, without asking the human.
Dismiss a sub-agent review finding that is clearly invalid, or that you strongly disagree with.
Flag to the human when decisions are truly hard or would have huge impact.
