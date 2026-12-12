# Applying ideas, reverting and undoing

The main agent reads this file at step 4, and again whenever it applies, reverts or undoes
an idea and can no longer see it: after the report too, when the human replies.

## Step 4: apply the trims and trade-offs

Apply duplicates first: they may delete code that other ideas would only reshape. Those are
then skipped as done, or planned anew against the code as it is now. Then apply the trims,
and the other trade-offs last, so fewer later changes build on what the human may undo.

For each idea, make a plan against the code as it is now:

- what replaces what,
- for a trim: evidence that the specified behavior stays for every reasonable input. For a
  deleted check, what makes it unreachable on every path to it. For a merge or a reshape of
  existing code, the inputs on which the versions could differ, why they don't, and the
  test that pins each one down; if you can't show that, it is a trade-off. For a new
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

**Snapshot every idea you apply,** so it can be reverted or undone on its own later. The
snapshots go into a run directory: `tmp/trim-code/<date>-<diff-slug>/` in the repository
when `git check-ignore -q tmp/trim-code/x` confirms it is ignored, otherwise
`/tmp/trim-code/<repository name>-<date>-<diff-slug>/`; never `.git`. If the directory
exists from an earlier run, add a suffix like `-2`. A snapshot is a tree id written to a
file. It uses a temporary index, so the human's index and branches stay alone and new files
are included. Shell variables don't survive between tool calls, so keep everything in files.
Run every git command here from the repository's root, and write `<run>` as an absolute
path: from a subdirectory, an undo silently skips the files outside it.

```
GIT_INDEX_FILE=<run>/index git add -A && GIT_INDEX_FILE=<run>/index git write-tree > <run>/R7.before
```

Take one snapshot named `start` before the first idea, unless you already took it for the
brief. Then, for each idea:

- Take `R7.before`.
- Apply the change, and run the tests for the files it touched, including files of existing
  code. A trim that only edits comments, or deletes code nothing calls, needs no test run.
- Once it is done and its tests pass, including the tests you updated for it, take
  `R7.after` and write its patch:

  ```
  git diff-tree -p --binary "$(cat <run>/R7.before)" "$(cat <run>/R7.after)" > <run>/R7-<idea-slug>.patch
  ```

  `git diff-tree` ignores personal settings that would make `git diff` write an unusable
  patch, like colors or an external diff tool.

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

When you revert, undo only that idea. An idea still in progress has no patch yet: take a
snapshot and reverse its difference from `R7.before` the same way. Never discard the diff's
own uncommitted work. Don't commit, unless the human or the calling skill's workflow asks
for it.

Before you report, check that each trade-off can still be undone on its own:
`git apply -R --check <patch>`. Where that fails, the report says which later ideas the undo
would have to be merged with.

## Step 7: execute what the human asked for

**To apply a decision,** plan and apply it as in step 4 above, with the same rules for
snapshots, tests and reverting. For a change in behavior, the plan says what exactly changes
and which tests assert the old behavior: update those, and delete the ones that only covered
it. An idea that turns out weak here is dropped; say so in a line, and don't ask about it
again.

**To undo or revert an idea,** undo the ideas that build on it first, then reverse its
patch: `git apply -R <patch>`. If later changes touched the same lines, merge instead, again
with the temporary index, so the human's index stays alone:

```
GIT_INDEX_FILE=<run>/index git add -A && GIT_INDEX_FILE=<run>/index git apply -R --3way <patch>
```

Resolve the conflict markers by hand, using the patch as the description of what to undo.
Run the affected tests, and report what you undid and the result. An undone duplicate goes
back among the decisions.
