---
name: trim-code
description: >-
  Make a working change simpler, with fewer concepts for a reader to understand: above all,
  get concepts the change built a second time back to one source of truth, then fix missing
  structure and local waste. Applies what keeps behavior and what the maintainer would most
  likely want, each with a clean undo, and leaves the rest as a short list of decisions. An
  optional level (safe, balanced, aggressive) sets how much it changes on its own. Use
  after implementing a change that works but is more complicated than its job needs, when
  asked to trim, slim down or simplify a change, or to cut bloat or duplication from
  agent-written code.
---

# Trim code

Agent-written code often works but carries more concepts than its job needs. The costliest
is a concept built twice: the codebase already knows whether a flight is late, but one
detail at the end of a long requirement convinced the agent it couldn't use that, so it
wrote a second check. From then on every reader has to find out which version is the truth,
and once the requirement is forgotten, nobody dares to merge them. Getting back to one truth
is this skill's main job; missing structure and local waste come after.

The measure is the concepts a reader must understand, not lines. A change can remove a whole
concept and barely get shorter; that is still the win.

You may apply changes that aren't provably behavior-preserving when the maintainer, the
human you report to, would most likely want them. The human should get a short list of real
decisions, not everything that isn't provably safe. In return, every such trade-off is
reported for review, with what it gave up and a clean way to undo it. This holds whether the
human called you or another skill or agent did: undoing costs them as much as approving would, and a
short decision list matters more than control in advance.

## Dependency check

<!-- #region dependency-check -->

This skill uses other skills from triskweline/skills, listed in the table below. Your harness may announce only some of the installed skills to you, so check which of them are installed by looking in its standard skill locations. A skill you do not find there is missing.

If all are available, say nothing about it and go on. For each missing skill, say in one line that it is missing and what you use instead: another skill you have that fills the role, guidance from the human's own agent instructions (e.g. a `CLAUDE.md` or `AGENTS.md`), or your own judgement. Then continue. Report each missing skill only once per conversation, even if this or another skill checks for it again. Where this skill's instructions name a missing skill, use your substitute for the rest of this run. Do not ask whether to install or what to substitute, and never install anything yourself.

<!-- #endregion -->

| Skill | Role in this skill |
| --- | --- |
| `/code-like-me` | Supplies the human's principles for code design, for deciding the ideas' outcomes. |

## Steps

You, the main agent, run these steps; the passes are sub-agents. Each step's instructions
are in this skill's `references/` folder: read the step's file in full when you reach it.

1. **Brief the passes:** `references/brief-and-groom.md`.
2. **The passes gather ideas:** they read this file and `references/passes.md`.
3. **Groom the ideas and decide their outcomes:** `references/brief-and-groom.md`. Load the
   `/code-like-me` skill first, unless you still have its full text in your context: it guards against simplifications that make code worse in
   other ways, like code so abstract it's hard to reason about. Its principles may give way a
   little, never a lot; where one truly contradicts this skill, this skill wins. The passes
   don't load it, so finding the balance is up to you.
4. **Apply the trims and trade-offs:** `references/apply.md`, with the snapshot script, the
   rules for a failing test, reverting an idea, and checking that each trade-off can still
   be undone. Never discard the diff's own uncommitted work, and don't commit unless the
   human or the calling skill's workflow asks for it.
5. **Report:** `references/report.md`.
6. **The human replies** `apply R9` to follow your lean, `apply R9B` for another way,
   `undo R3`, `discuss R9`, `discuss`, or nothing: `references/report.md`. Nothing more is executed until
   then.
7. **Execute what the human asked for:** `references/apply.md`, under "Step 7".

## Terms

- **The diff** is the code change you are trimming: a commit range, a list of commits or
  uncommitted work, optionally limited to some paths, as it was before trimming began.
- **Existing code** is every line the diff neither adds nor modifies.
- **Specified behavior** is what the requirements, specifications or docs ask for, what
  tests pin down, and what code in this codebase uses. Not a detail nobody could sensibly
  rely on, even where a test pins it down: the order of keys in a JSON object, whitespace,
  a typo in a message. A changed error type, a different error winning, or new keys in a
  response do count. **Extras** the diff added that nobody asked for and nothing outside the
  diff uses, like another export format, an option or a friendlier message, aren't
  specified yet, not even by the diff's tests for them; call something an extra only when
  you know the requirements well enough. How a requested feature handles a special case is
  specified, even where nobody wrote it down. Pin-down tests written while trimming don't
  make anything specified.
- **Scope.** Change existing code only to serve the diff: to let it use existing code, or to
  get back to one truth. When the diff uses or rebuilds an existing concept, in scope are
  that concept, other existing versions of the same knowledge, and the callers that must
  change for them to merge: this is the cheapest moment, and otherwise the diff cements an
  arbitrary choice between them. Merging versions that both existed before the diff has a
  higher bar, though (see "Duplicates"). Other duplicates in those callers or versions, and
  duplicates found elsewhere by chance, are left alone. Anything else is cleanup and out of
  scope.
- **Level:** how much you change on your own, set by the human or a calling skill:
  - **safe:** apply only trims. A would-be trade-off becomes a decision if it is worth one,
    otherwise "not pursued".
  - **balanced** (the default): also apply trade-offs. This skill describes this level.
  - **aggressive**, only on explicit request: also take decisions where a reasoned
    assumption, like "no old records without an airline are left", gives you a strong lean;
    report them as trade-offs that name the assumption. These stay decisions: deleting data,
    weakening protective checks, questioning what the human explicitly agreed to, and
    applying a requirement detail to every caller.

## Concepts

A **concept** is something a reader has to understand: a domain notion (a late flight, a
working day), a representation of data, a protocol, or a mode an abstraction branches on. A
duplicated domain notion weighs the most.

**Judge by the knowledge, not by the number of units.** What matters is whether a piece of
knowledge (how a delay is calculated, when someone counts as working) exists once or twice,
not how many functions or parameters there are. A shared helper with two thin callers holds
the knowledge once. A parameter that lets a new use reuse most of an existing function beats
a copy.

**Unify knowledge, not shapes.** Two pieces of code are the same knowledge when they would
have to change together, for the same reason. Code that only looks alike, like two similar
queries answering different questions, stays separate even when a helper could serve both:
the next change to one would have to fight the other. So do two checks that agree today but
could change for different reasons: a delay report may one day count flights as late from
fifteen minutes, while passengers should still hear about every delay. A parameter whose
values pick between bodies that share little is two functions in one shape. Two concerns
also stay separate when one could be needed without the other: booking a desk and booking
lunch stay apart even if every caller does both; a third function that calls both is fine. A
requirement detail on top of a concept, like "late by more than five minutes", is still the
same concept.

### Duplicates

First ask whether a candidate is the same knowledge, by "Unify knowledge, not shapes". If
clearly not, it goes to "not pursued". If you are still unsure after reading both versions'
callers and history, it is a decision: why code exists is often something only the human
knows. Only when it clearly is the same knowledge is it a duplicate.

Every duplicate names its **cause of divergence**: "The diff built its own X instead of
using Y because Z", where Z is a requirement detail (quoted), an obstacle in Y's shape, or
nothing visible: the author didn't find Y. Its ways back to one truth:

- **drop the detail** Z and use Y,
- **unify** X and Y into one implementation that covers Z, e.g. Y with Z as a parameter, or
  a thin version that adds Z and leaves the rest to Y,
- **accept the duplicate**, and name its cost: two truths from now on.

For each input on which the versions differ, say whether the difference comes from Z or is
an accident. A difference with a reason you can point to in the code counts like Z, e.g.
cancelled flights left out because they get a notice of their own. Only Z may make the
versions differ. Where the difference is an accident, the new code takes Y's behavior. A merge
that changes any caller's answer is never a trim; a unify that keeps every caller's answers
can be one.

When both versions are existing code, the human reviewing the diff may know neither. Merge
them on your own only when that is straightforward, low-risk and easy to review: both give
the same answers, and few callers change. Otherwise it is a decision, an unused opportunity;
so is which one is right where they differ, unless the difference would show up as an error
and is plainly unintended. If Z
might be the right rule for every caller of Y, offer that as a decision; never apply it on
your own.

**When in doubt, unify:** it keeps the requirement and ends with one truth. Drop a
requirement detail on your own only when it is probably a wrong memory, which takes all of
these:

- It is a side note or context, far from the core of the requirement: a description of
  existing behavior ("as usual", "like everywhere") or a remark in passing. A detail close
  to what the requirement is about is a new wish, even when the code contradicts it.
- The code clearly contradicts it: the existing behavior is consistent across the codebase.
- Following it would change or duplicate an existing feature beyond what the requirement
  asks for.
- The human didn't explicitly agree to it, and nothing in your brief explains it.

Then use Y, as a trade-off that quotes the detail and says what the code does instead. If
any of these is in doubt, unify, and offer dropping the detail as a decision.

Only a decision about the code structure itself ("keep these two separate") protects a
duplicate; a requirement detail doesn't. A detail the human explicitly agreed to, by
choosing or raising it (approving a plan as a whole doesn't count), is kept: unify both
implementations into one that covers it. Question it only when building revealed a
substantial refactoring opportunity or cost nobody saw then, and always as a decision that
names the agreement and the new information.

**One rule in two forms.** Sometimes one rule seems to need two forms: a database scope and
a method on one record, or the same wording for the browser and a background job. First
check whether one form could serve every consumer: move the logic to the layer they all
share, give it an output that assumes no format (a small value, not markup), and let each
consumer only format it. That is worth it when the logic is too large, or changes too often,
to trust two copies, like a switch over every kind of history event. Where the second form
is small, or there is a strong reason it must exist on its own, accept the pair and make
drift less likely: a comment in each naming the other, the forms side by side, or a test
that they agree. Such a pair is no decision; it is reported as a simplification with
unchanged behavior.

A duplicate is never dropped silently. It ends merged, accepted as two forms of one rule,
kept on purpose with its reason, or among the decisions, also when a merge was tried and
undone. Keep it on purpose only when you are sure it should stay.

### What doesn't count as simpler

- Shorter but denser: several statements packed into one line, a long call chain, a nested
  ternary, a clever trick, metaprogramming or a generic mechanism where two explicit cases
  would do. If a reader has to take it apart to understand it, it isn't simpler.
- Don't lose intent or move knowledge. A function whose name says what the code means stays,
  even with one caller, and so does a variable used once that names an expression, like
  `shipping_address = order.current_invoice&.address`. A rule stays where the project keeps
  that kind of rule: an authorization rule used by a single controller still belongs with
  the other authorization rules.
- Don't add types or structure that only add boilerplate.
- Don't trim tests for their own sake: repetition in tests is often deliberate: overlapping
  coverage across layers, or independent setup instead of shared hooks. When code is deleted
  or merged, its tests go or move with it. Code that only a test reaches, a single branch
  included, is dead code and goes with its test.
- Naming and style are for other reviews.
- The result must be easier to understand, not just different: a reader shouldn't have to
  jump back and forth between two places to follow one call.

## Outcomes

Each idea ends in one of three outcomes:

- **Trim:** it keeps the specified behavior for every input that no type, database
  constraint or code on every path rules out. Show that with tests or evidence in the plan.
  Applied.
- **Trade-off:** it changes specified behavior, or can't be shown to keep it, and the
  balance below says the maintainer would want it. Applied, and reported for review.
- **Decision:** the balance says the maintainer should choose. Left for the human.

Ideas worth none of these are **not pursued** and stay out of the report.

A bug fix is a trim when it is certain: a concrete input violates a requirement you can
quote, and the fix is local to the diff. Otherwise weigh it like any behavior change.

Weigh five questions:

1. How much simpler does it make the code? A concept gone, one truth restored, much code
   removed.
2. How sure am I that the maintainer wants it?
3. How bad is it if I'm wrong: who is hurt, how much, and would it show up soon as an error
   or go unnoticed?
4. How hard is it to undo once deployed?
5. How hard is it to review? Count what a reviewer has to think through, not lines: a
   mechanical rename across hundreds of files is easy, three changed lines in a domain rule
   are not.

Count test code far below app code in questions 1 and 5; adding tests that pin down
behavior, or prove a change harmless, is cheap.

**Balance.** The answers rarely agree. Choose the outcome the maintainer would choose if
they knew everything you know: start from this project's conventions, how the code is used
and the reasons given in the requirements; where those say nothing, your own engineering
judgement decides. Serve three aims together: clearly simpler code, a risk the maintainer
would accept, and little left for them to decide or review. Each may give way a little for
the others, none recklessly. When one would have to give way a lot, look for a smaller
version of the idea before you fall back to asking. Judge by the common, realistic case, not
by extreme cases that nothing points to.

- **Giving way a lot** looks like: harm that goes unnoticed for long (quietly deleted
  archived records, slightly wrong numbers), data or mail that can't be taken back, existing
  code changed in ways hard to review far beyond what the idea saves, a second truth kept
  just to avoid a question.
- **Spend decisions** on what only the maintainer can tell: why a detail was asked for,
  whether a risk is acceptable. Your own unease is a poor reason to ask.

Typical cases:

- **Loud or silent.** If being wrong would show up as an error that a code change repairs,
  and the case is rare, a medium lean is enough to apply. A case is rare when you can't name
  a realistic way it happens, or code and common knowledge say it seldom does (users older
  than 100): a fallback for a chat message the API might reject, when formatting and length
  are clean, can go: let it raise. Where the code shows a realistic way, like a column a
  later migration added and never filled for old records, the error would hit real users:
  keep the fallback; if that costs a lot of code, make it a decision that says what would
  settle it (do such old records still exist?). If being wrong is silent (other numbers,
  other recipients) or outlasts an undo (data written, mail sent), apply only with a strong
  lean.
- **Defensive code.** A guard against the code's own mistakes goes: a method that checks
  every argument of its own callers for type and value, a fallback for a case nothing can
  produce, a rescue around code that can't raise: an early error is enough, and if the case
  ever happens, the developers get an error report. A fallback for a case the schema or the
  outside world allows is not a trim: weigh it by "Loud or silent".
- **Prompts.** Text an LLM executes, like a prompt, is code, but changing it changes
  behavior silently: a decision, unless an evaluation shows the effect.
- **Data and protective checks.** Removing data, and weakening a protective check, is almost
  always a decision; apply it only in plainly harmless cases, like a column the diff itself
  just added. Protective checks guard what gets stored or sent: authorization, validations,
  database constraints, locks, protection against double processing, limits on what a client
  may send, and code that keeps old data or old clients working. They are neither checks
  nothing can trigger nor extras.
- **Dependencies.** A small library that replaces custom code is a normal judgement call; a
  dependency the project commits to, like an ORM, a framework or a build tool, is almost
  always a decision.
- **Worth a decision.** A decision is an idea that would gain a lot, usually a concept
  removed or one truth restored, but that you're unsure of, where the human's answer would
  settle it. Smaller ideas you wouldn't apply, ideas you're sure to leave alone, and ideas
  whose gain lies mainly in tests, go to "not pursued"; a duplicate you keep is kept on
  purpose.
- **Unused options, formats or parameters** of existing code may go, as a trade-off.
- Schema changes, public APIs nobody relies on, and changes users notice are all fine when
  the balance holds.
