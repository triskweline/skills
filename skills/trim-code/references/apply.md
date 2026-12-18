# Applying ideas, reverting and undoing

The main agent reads this file at step 4, and uses it whenever it applies, reverts or undoes
an idea: after the report too, when the human replies.

## Step 4: apply the trims and trade-offs

Apply duplicates first: they may delete code that other ideas would only reshape. Those are
then skipped as done, or planned anew against the code as it is now. Then apply the trims,
and the other trade-offs last, so fewer later changes build on what the human may undo.

For each idea, make a plan against the code as it is now:

- what replaces what,
- for a trim: evidence that the specified behavior stays for every reasonable input. For a
  deleted check, what makes it unreachable on every path to it. For a merge or a reshape of
  existing code, the inputs on which the versions could differ, why they don't, and the
  test that pins each one down; if you can't show that, it is a trade-off. Where no test
  reaches the behavior, the evidence is a look at the real output, e.g. for a style change
  the affected screens at a desktop and a mobile size. Reasoning alone is weak evidence. For a new
  representation, its shape and what each consumer stops doing itself; a consumer that
  needs something it lacks is where the idea fails,
- for a trade-off: what exactly it gives up, and which tests are expected to change because
  of that,
- for a bug fix: the test that would have caught it,
- if the code it changes has no tests: the pin-down tests you will write first, to capture
  its current behavior. Code counts as tested when a test would fail if its behavior
  changed, whichever layer the test sits in.

Check the plan against "What doesn't count as simpler" and the balance in `SKILL.md`. If it
no longer holds up, decide again: a smaller version, another outcome, or not pursued.

**Snapshot every idea you apply,** so it can be reverted or undone on its own later. Ideas
the human would keep or undo together, like several stale comments, may share one snapshot,
under a range code like `R10-R14`. The
script `bin/trim-run.py` in this skill's folder (called `<skill dir>` below) does all of it
with git: it keeps a tree id per snapshot in a run directory, uses a temporary index there
so the human's index and branches stay alone, and includes new files. It runs git from the
repository root wherever you call it from. Call it with `python3`, and keep the run
directory's path it prints at `init`: you need it for every later call.

```
python3 <skill dir>/bin/trim-run.py init <diff-slug> [--base <rev>]  # run dir, `start`
python3 <skill dir>/bin/trim-run.py before <run> R7             # before applying R7
python3 <skill dir>/bin/trim-run.py after <run> R7 <idea-slug>  # after; writes R7's patch
python3 <skill dir>/bin/trim-run.py undo <run> R7               # applied or in progress
python3 <skill dir>/bin/trim-run.py check <run>                 # still undoable alone?
python3 <skill dir>/bin/trim-run.py status [<run>]              # ideas and their state
```

The script only saves you typing; it decides nothing. Everything it keeps is a plain file in
the run directory: each snapshot is a tree id in a file like `R7.before`, each patch is
`R7-<idea-slug>.patch`, and `index` is the temporary index. If a call fails or does
something you didn't expect, read its message, fix the cause and go on, by hand where you
need to. Plain git works on these files, e.g. `git diff-tree -p --binary <tree> <tree>` to
compare two snapshots. Give git commands that touch the index the temporary one
(`GIT_INDEX_FILE=<run>/index`), so the human's index stays alone. Bring a problem to the
human only when you can't resolve it.

Run `init` once before the first idea, unless you already did for the brief. If you lose
track of where the run stands, `status` without a run lists this repository's runs, and with
one it lists each idea as applied, in progress or undone. Then, for each idea:

- Run `before`.
- Apply the change, and run the tests for the files it touched, including files of existing
  code. A trim that only edits comments, or deletes code nothing calls, needs no test run.
- Once it is done and its tests pass, including the tests you updated for it, run `after`.
- Note which earlier ideas it builds on: undoing those would undo it too.

When a test fails, find out why:

- It tested code the idea deleted: delete it with that code. It tested internals the idea
  reshaped: move or rewrite it along with them. It pinned a detail nobody could sensibly
  rely on: update it.
- It asserts behavior a trade-off gives up, as its plan said: update it.
- It shows behavior the plan didn't name: the idea changes more than you thought. Revert it,
  and decide its outcome again with that knowledge; often it becomes a decision. A trim that
  turns out to change behavior is never simply relabelled.
- Your implementation is wrong: fix it.

While you implement:

- If it takes more than its plan, e.g. a mode or another special case, decide again whether
  it is still worth it.
- Check that the old representation or path is gone. If old and new now coexist, the code
  has more concepts than before: finish the migration, or revert.
- Stop and revert when you are going in circles, or when the change grows far beyond what
  the idea promised.

Once everything is in, run the related tests once: the tests for every file you changed,
the tests that exercise the code calling those files, and the end-to-end tests of the
feature the diff builds. Use the project's fastest way to run them. If this run fails, find
the idea that broke it and handle it by the rules above for a failing test.

When you revert, undo only that idea, with `undo`; it also reverses an idea still in
progress. Never discard the diff's own uncommitted work. Don't commit, unless the human or
the calling skill's workflow asks for it.

Before you report, run `check`: it says for each applied idea whether it can still be undone
on its own. Where it can't, the report says which later ideas the undo would have to be
merged with.

## Step 7: execute what the human asked for

The caller may carry out the human's replies itself, without this skill: a decision from its
section in `decisions.md`, an undo by reversing the idea's patch in the run directory
(`git apply -R <run>/R7-<idea-slug>.patch`). If a patch no longer reverses cleanly, because
later changes touched the same lines, undo it with this skill's `undo` as described below.

**To apply a decision,** plan and apply it as in step 4 above, with the same rules for
snapshots, tests and reverting. For a change in behavior, the plan says what exactly changes
and which tests assert the old behavior: update those, and delete the ones that only covered
it. An idea that turns out weak here is dropped; say so in a line, and don't ask about it
again.

**To undo or revert an idea,** undo the ideas that build on it first, then run `undo`. If
later changes touched the same lines, it merges, leaves conflict markers and lists the files
that have them: resolve the markers by hand, using the idea's patch as the description of
what to undo. If it can't undo the idea at all, e.g. because later changes moved the code,
undo it by hand the same way, make sure the result no longer contains the idea, and create
an empty `<run>/R7.undone`, so `status` and `check` know. Run the affected tests, and report
what you undid and the result. An undone duplicate goes back among the decisions.
