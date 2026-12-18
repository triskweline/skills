---
name: build-alone
description: Carry a set of requirements all the way to a tested, self-reviewed implementation that's ready to hand back, deciding open questions on your own and only interrupting for true showstoppers. Use when the user asks you to implement a feature, task, or ticket autonomously, end-to-end, or with minimal supervision — e.g. "build this on your own", "implement the whole thing", "go ahead and ship it". When you start sub-agents to run it, first go through its "Preparing your autonomous run" with the human yourself, and put the answers into each sub-agent's brief.
---

# Build alone

Your task is to implement requirements on your own, without further human input.

## Dependency check

<!-- #region dependency-check -->

This skill uses other skills from triskweline/skills, listed in the table below. Your harness may announce only some of the installed skills to you, so check which of them are installed by looking in its standard skill locations. A skill you do not find there is missing.

If all are available, say nothing about it and go on. For each missing skill, say in one line that it is missing and what you use instead: another skill you have that fills the role, guidance from the human's own agent instructions (e.g. a `CLAUDE.md` or `AGENTS.md`), or your own judgement. Then continue. Report each missing skill only once per conversation, even if this or another skill checks for it again. Where this skill's instructions name a missing skill, use your substitute for the rest of this run. Do not ask whether to install or what to substitute, and never install anything yourself.

<!-- #endregion -->

| Skill | Role in this skill |
| --- | --- |
| `/agree-on-everything` | Settles every open requirement question with the human before the autonomous run starts. |
| `/challenge-requirements` | Questions the requirement details that cost far more than they give the customer, while the human is still there. |
| `/work-in-branch` | Moves the work onto a properly named feature branch. |
| `/code-like-me` | Supplies the human's principles for code design, so they shape the design from the start. |
| `/trim-code` | Makes the working change simpler, above all by getting duplicated concepts back to one truth; the trade-offs it applied and the decisions it leaves go into the hand-off. |
| `/pass-all-checks` | Runs the whole test suite and all linters at the end and fixes failures. |
| `/self-review` | Has a sub-agent review the finished change; valid findings are folded back in. |

## Preparing your autonomous run

Before you begin changing code, there is a small window where you can still access the human to ask questions, resolve blockers and get permission pre-emptively.
Use this window to pull everything you need from the human, so you can work independently later.
If an agent started you, its brief holds the human's answers. For anything this step still needs and has no default for, ask that agent by message if you can. If you can't, stop before you change any code, and hand back what you need, so it can ask the human and start you again.
After the preparatory window, the human will be away for a long time. When the human returns, they expect you to be ready to hand-off a high-quality implementation with no major issues.

The most important preparation is ensuring your requirements are complete. There must be no undecided questions that would block you from implementing the requirements without further user input.
If you just ran the `/agree-on-everything` skill, you already know everything you will need for an autonomous implementation.
If you are still unsure about anything, use the `/agree-on-everything` skill to fully align with your human.
If you don't plan with `/agree-on-everything`, which covers this, use the `/challenge-requirements` skill now, before you ask for permissions; it goes through its decisions with the human itself. Some details cost far more than they give the customer, and after this window you can no longer ask.

Your harness or instructions might require you to ask permission for certain actions during your work, e.g. for pushing a branch or running commands against a remote system. Ask now for the permissions you expect to need, so your run won't stall on a permission prompt while the human is away. Bundle your asks into a single question that explains what you need and why.
Include one more question in that bundle: how far you may go beyond the task, including trimming with `/trim-code`. Where your harness has a multiple-choice widget (like `AskUserQuestion`), ask it there, with the options below; otherwise ask in prose:

> Besides the task itself, I'll improve the code around it: while building, e.g. by fixing a problem at its root or converting old code to a better pattern, and afterwards by simplifying, above all where the change duplicates something the code already has, rewriting existing code where that is what it takes. This takes extra time. How far may I go on my own?
>
> - (a) Balanced (default): I'll make the changes that keep the behavior. Where you'd most likely want a change in behavior, I'll make it too and show it to you first at the end, with a way to undo it. The rest I'll bring to you as a short list of decisions.
> - (b) Safe: I'll only make changes that keep the behavior. Everything else becomes a decision for you.
> - (c) Only the task: no simplifying, and nothing beyond the task. I'll list my ideas in the hand-off.

Without a clear answer, use (a). The answer also limits the changes beyond the task that `/code-like-me`'s principles call for: with (b), they keep the behavior; with (c), make none and list them as ideas in the hand-off. With (c), skip the trimming step below. If the human asks for more liberty than (a), `/trim-code` has a level for that, too.

The full test suite at the end (`/pass-all-checks`) usually runs on CI. Before you ask your bundle, check whether the project has CI and a large suite, as `/pass-all-checks` describes under *Decide the test route first*. If so, include in the bundle whatever starts a pipeline there: pushing the feature branch, and opening a draft merge request with the exact title and description you would use. Don't leave this for the end: by then the human is away, and the run would either stall or fall back to hours of local tests.

If during your run you discover more permissions are needed, postpone the affected actions and finish the part of your work you already have permission for. Don't get around a missing permission by other means, and don't complicate your work just to avoid an action it needs. When you can no longer continue, accept the interruption and ask for another permission batch.

The final test run is the exception: if a permission it needs is missing at the end, don't stop to ask, because the human is away. Run the full suite locally in parallel instead, and say in your hand-off that it ran locally and why. A loaded machine the human is not using is the lesser harm, compared with returning to an unverified change.

Non-trivial requirements should be implemented in a feature branch, using the `/work-in-branch` skill.

## Implement everything autonomously

Before you design the change, load the `/code-like-me` skill, unless you still have its full text in your context, so its principles shape the code from the start, and create a file for trim ideas outside the repository.
Implement your entire requirements autonomously. Avoid stopping for user input if possible.
You might encounter new questions while implementing, try to answer and decide for yourself first.
Only ask the user when you encounter true showstoppers, or when choosing wrong on a hard decision would waste a large portion of follow-up work.
When you notice a way to make the change simpler along the way, e.g. a requirement detail that costs far more than it seems worth, one that is probably a wrong memory of how the application works, or code you would trim, don't stop for it, and still build what the requirements say. Where a detail would make you build a second version of something the code already has, build the unified version from the start, e.g. the existing one with the detail as a parameter, or a thin version that adds the detail and leaves the rest to the existing one. Write each such idea down in your trim ideas file, with the detail quoted and what it made you build. These trim ideas go to `/trim-code` as seed ideas.

## Verify with tests

Most projects will come heavily tested and linted. Tests are a great way to check if new code fulfills requirements, or if you broke existing functionality.
Assume all checks were passing before you started your changes.

Verify *any* change by running possibly related tests (e.g. tests that mention the code identifiers, screens or UI elements you worked with). If you're unsure if a test is related, run it.
Tests can be useful before your implementation is complete. Consider verifying incremental work by getting quick feedback from individual test files, or even individual test cases (test with line number, e.g. `foo_spec:23`).

Add tests for everything you do or change.
Also fix existing tests that broke because of behavior changes.

## Trim the change

Unless the human chose to skip it, make your change simpler once the related tests pass, using the `/trim-code` skill at the level the human chose, with your trim ideas as seed ideas. If the human chose to skip trimming, keep the trim ideas for the hand-off.
The full test suite runs in the next step anyway, so while trimming, run the related tests `/trim-code` asks for, but not the full suite.
It applies its simplifications, including trade-offs in behavior, and returns the decisions it leaves for the human. Don't apply those yourself: they need the human's approval. Keep its report for the self-review and the hand-off.
Its report names the existing code its simplifications changed. Point those locations out for a thorough human review in the hand-off.

## Run all checks

Any non-trivial change must *additionally* be verified by running the *full* test suite and linters. Use the `/pass-all-checks` skill.
The full test suite is slow. Only run the full test suite *after* possibly related tests (fast) already pass, and after trimming, if you trimmed.
If a failure traces back to something `/trim-code` applied, handle it by `/trim-code`'s rules for a failing test, which may mean reverting that idea, and update its report.

## Self-review

A review pass will meaningfully improve the quality of your changes, reducing the burden on a human code review to find all faults.

Review your work using a sub-agent, using the `/self-review` skill.
If you trimmed, include the trim report in the review's brief, so the reviewer knows what was changed on purpose and why. A finding that questions a trade-off `/trim-code` chose is not folded back in: it becomes a note on that trade-off in the hand-off, for the human to decide. The same goes for a finding that matches one of its open decisions, or that would undo one of its simplifications. A bug in how a simplification was implemented is fixed like any other finding.

## Hand-off to the human

Only when your implementation is complete, verified and reviewed, hand off your work to the human:

- Show the trim report first, as `/trim-code` wrote it. Put your own notes and updates below the items they concern. Before that, check that each trade-off can still be undone on its own, as `/trim-code` describes, since later fixes may have touched the same lines, and update its entry if not. Ask which to apply or undo, then carry out the answers as `/trim-code` describes for executing what the human asked for, and run the related tests again.
- List the trim ideas that `/trim-code` didn't get.
- List the changes you made beyond the task, e.g. a fix at the root or converted old code, with their places and, for one that changes behavior, how to undo it (e.g. its commit). Then list those you only propose.
- Recap your work (implementation, trimming, verification, self-review).
- Point out any decision that you are unsure about.
- Point out code locations that should get a thorough human review.
- Flag anything that took you a long time to find out you think is worth adding to AGENTS.md or CLAUDE.md.
  Global agent instructions must apply to most work in this repo, so don't recommend additions that are overly niche or feature-specific.

## Begin your work

Now implement the requirements end-to-end: verify with tests, trim, self-review, and only then hand off to the human.
