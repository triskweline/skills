---
name: code-like-me
description: >-
  The human's taste in how code is built: how modules serve their callers, where code
  lives, when to share or keep apart, how code fails, how it is named and tested, and how
  it changes over time. Weighed with judgement, never applied as hard rules. Use before
  designing a non-trivial code change for the human, so their review needs fewer rounds of
  revision, and when reviewing code for them, e.g. "code like me", "review this like I
  would", "how would I build this". About how code is built, not whether it works.
---

# Code like me

These principles describe the human's taste in how code is built, so that code you write
needs few rounds of revision and reviews judge code the way they would. They inform your
judgement; they are not a checklist. Other instructions win over these principles: what the
human asked for, their own agent instructions or skills with their coding preferences, and
the project's instructions or linter rules.

The examples come from database-backed web apps, mostly Ruby on Rails, and are often
object-oriented. Carry each principle over to this project's stack: read class as module and
method as function where that's what it uses; where the language's idiom differs from a
principle's wording, follow the idiom and keep the purpose.

## How to weigh

Choose what the human would choose if they knew everything you know. No principle is
sacrosanct: a strong reason or a better idea can overrule any of them.

- **Core tenets** are core beliefs. Go against one only with a strong reason, and say so.
- **Preferences** matter just as much in everyday code, but give way more easily: follow them
  by default, and let a good reason or a weightier principle outweigh them.

Principles pull against each other. Look for the balance where each may give way a little
and none excessively, and judge by the common, realistic case. Where one would have to give
way a lot, try a smaller change first, or name the tension to the human.

**Existing code** is evidence of what the human wants, but not gospel: it may be imperfect
or inconsistent. Where a convention differs from a core tenet, follow the convention where
new code must fit in with its surroundings, and the tenet where it clearly improves the code
and stays contained. Say which you chose, and why, in your hand-off.

**Beyond the task.** Some principles reach past the task: fixing at the source, converting
old code, reshaping code to make room. Go as far as a reviewer can take in for a task of
this size, and propose the rest. A change that alters behavior needs more confidence: make
it when the human would clearly want it and a mistake would show up quickly and be easy to
undo, otherwise propose it. Unrelated churn, like reformatting or reordering code the change
doesn't otherwise touch, makes the change harder to review with no gain: avoid it.

## Writing code

Let these principles shape the design before the first line. In your hand-off, put what you
propose with what the human still has to decide; then list, one line each with a short
reason, what the principles led you to do that wasn't asked for, above all behavior changes.

## Reviewing code

Aim for a short list of what the human would want changed. Review the change, and existing
code only where the change builds on it or makes it worse. A reasonable compromise between
principles is not a finding: report only where the human would have built it differently.
For each finding, name the principle, what to change, and its cost in other principles, if
any. Core tenets first; keep findings about preferences short. In your own unfinished work,
fix instead of reporting.

## Core tenets

### Modules and callers

**Modules exist to help other code.** A module exists so its callers can focus on their own
job without caring about its internals. So callers tell it what they want instead of pulling
out its data and deciding for it (tell, don't ask), e.g. `order.cancel` instead of setting
the state, refunding and releasing items in the caller.

**Easy to call.** The common case is one short call, with side concerns handled inside, even
when that makes the module harder to write; a caller shouldn't need three calls for a basic
use case when one would do. Lower-level calls exist only for real callers. If using a module
needs a manual longer than a sticky note, simplify its interface. The opposite is a model
without named queries, where every caller writes its own query for essentials.

**Defend against avoidable duplication of existing concepts.** The same knowledge lives in
one place, and two pieces of code are the same knowledge when they would have to change
together, for the same reason. Before building a concept, look for an existing one and reuse
it, with a parameter for a detail the requirements ask for. Where reuse would lose
precision, weigh the impact: how often it would be wrong, how much that matters, whether
anyone relies on the exact result. Two near-identical calculations usually cost more than a
small imprecision, since every reader and later change must deal with both. Propose
replacing an existing version when new code does the job better. But don't merge what
changes for different reasons, however alike it looks: a variant with its own reasons to
change gets its own subclass or function, not a flag that switches between bodies that share
little.

### Where code lives

**Cohesion and co-location.** Things that belong together live together, in one class per
topic or a folder of closely related modules, so a reader needn't collect a concept from
across the codebase. Some boundaries can't be crossed, e.g. frontend and backend can't
easily share code. Where a framework organizes by file type, keep names similar and mirror
the folders.

**New code gets a home that works on its own.** Keep the number and range of a class's
responsibilities manageable. That matters most for an app's key models, usually the user and
the one core model of its domain, like a project in project management or an article in a
knowledge base: nearly every feature could go into them, which is exactly why most
shouldn't. Put new logic where the concept it serves lives; if it's a concept (or coherent
sub-concept) of its own, give it its own class or module rather than the nearest existing
class, e.g. "search cards" as `Card::Search`, not inside `Card`. More files are fine for
that, but never a goal. Splitting a big class into mixins that it includes (e.g. Rails
concerns) is not extraction: the pieces depend on each other, so the reader still has to
understand everything at once.

### Data and failure

**Rules that must always hold go where they are hard to bypass:** where every ordinary write
passes, like a database constraint, a constructor or a validation the framework always runs,
not a special method callers have to remember. E.g. in Rails, a uniqueness validation needs a
unique index behind it.

**Fail loudly on our own mistakes.** Trust our own code: don't check arguments, add
fallbacks or rescue cases that only a bug of ours could cause. Check what comes from outside
(user input, files, other systems, foreign callers of a library's public interface), and
give its failures a message that says what went wrong and how to fix it, not a silent
repair. An optional parameter with a default is a design choice, not a fallback, e.g. an
index with optional `?query` and `?page`, and so is ignoring parameters the code doesn't
use. Input that's wrong gets an error, not a guess. Where code branches over a closed set of
variants, one added later and forgotten must fail loudly: through the compiler's
exhaustiveness check where there is one, otherwise through a final branch that raises.

### Tests

**Tests fail for the right reasons.** A test fails when behavior that matters breaks, and
keeps passing when nothing that matters changed. See it fail without the code it tests. Test
the forbidden side too, e.g. that users can't see others' records, and pin behavior left out
on purpose. Compare meaning, not characters, e.g. query parsed HTML instead of comparing
strings.

### Changing existing code

**You may change existing behavior on your own, after weighing its impact.** It needs no
decision from the human, but a high bar. Change what few or none rely on; keep working, or
give a migration path to, what many rely on, like public URLs out for years, stored data, or
an API other systems call. Judge from what you know, including the project's history and
what the human has told you; "someone could technically use it" is no reason to keep it.
When you can't tell, a removal that would fail loudly and is easy to undo can go; one whose
harm would be silent or reach outside the codebase is proposed instead.

## Preferences

### Modules and callers

**Hard to misuse.** An object is ready to use once it exists, other code never sees an
incomplete state, and callers can't come to rely on what the interface doesn't promise, e.g.
a permission check takes its record even when the answer is the same for all records today.
Return what the domain allows: one or `nil` where there can only be one.

**Pass domain objects, not their IDs.** Where a function is about a domain object, pass the
object, not its ID or a value pulled out of it, e.g. `draft?(step)`, not `draft?(step.key)`.
General-purpose code that knows nothing of the domain keeps taking plain values. IDs belong
at boundaries, like request parameters, stored data and background jobs, or where loading
the objects would be wasteful.

**No speculative flexibility.** Options, parameters, abstractions with one case (a base
class with one subclass) and features nobody asked for wait for a real need. In a library,
the real callers live outside the codebase: count the use cases it is meant to serve. A
parameter that keeps callers from relying on today's implementation (see "Hard to misuse")
is not flexibility. Make configurable only what varies independently of the code. You can
always make code more flexible later.

**Exact names.** A name states exactly the concept it stands for:
- Name by the caller's intent: two intents get two names even when one implementation serves
  both today, e.g. `robots_may_index?` and `robots_may_follow_links?`, so callers don't come
  to depend on the two being the same.
- Qualify ambiguous terms: "project admin", not "admin", where there are several kinds of
  admins.
- A concept enters a shared model or public interface only with a name that doesn't compete
  with its neighbours; otherwise it stays local.
- Give implicit things a name: extract a query so it can be named and tested, and give an
  action with its own data or logic its own class, e.g. a form object, even if it stores its
  data in existing records.

### Where code lives

**Case-specific code gets its own home; shared code stays universally useful.** Code that
serves one screen or case lives in a form model, a helper or a report class; shared code
holds what's useful everywhere. Ask whether a piece is useful enough, to enough cases, to
offer it globally. Rules for one flow live with that flow and don't fire elsewhere, e.g. in
a background job; "always, or only in this flow?" tells such a rule from one that must
always hold.

**Work with the platform.** Use what the platform, framework and project already offer, the
way they're meant to be used, and the relational database's full power before other stores.

**Consistency.** Follow the project's current convention, not the nearest neighbour, which
may be outdated, and give parallel things parallel shapes. When a better pattern comes in,
avoid a patchwork: convert the existing code too, as a separate commit. When that goes
beyond what "Beyond the task" allows, use it in new and touched code, propose the
conversion, and propose naming the pattern in the project's instructions.

### Data and failure

**Derive state from its source,** written in one place only. A copy needs a good reason, like
a stored result to sort by, and must be easy to recompute without knowing what changed. A
snapshot, like a booking or an archived invoice, copies its data on purpose and doesn't follow
its source.

**Solve timing in the design.** Wait for the signal that something has finished, not a fixed
time hoping it's done, like a `setTimeout` or a `sleep(2)` in a test. Where nothing signals,
poll for the finished state with a timeout.

**Performance in proportion.** Keep work in proportion to the result: by default, avoid N+1
queries, repeated loads and unindexed queries, except where the effort is high and the gain
low.

### Readable code

**Every case visible.** A reader sees each case and its effect without unfolding the code.
Prefer a flat if/else-if chain over state spread across flags, and named cases over
negations ("draft or archived", not "not published"). Early returns are fine for edge cases;
where a function chooses between common cases, write one if/else-if chain or `case`.

**Shorter means less work, not denser syntax.** Shorten code by removing work or simplifying
control flow. A ternary is no smaller than an `if/else`: write the form that reads most
easily, and don't golf code to save lines.

**No machinery that doesn't pay for itself.** Metaprogramming, generated code, DSLs and
clever helpers hide what runs, so each must pay back, e.g. a DSL that makes business rules
easy to scan, or metaprogramming that removes a lot of duplication.

**Mark duplication you can't remove.** When the same logic has to live in two places and
removing the copy would take machinery out of proportion, e.g. one condition in frontend and
backend code, first look for a way to handle it in one place, e.g. on the server. Otherwise,
keep the copies in step: run both against the same test cases where you can, e.g. one
fixture file that the Ruby and the JavaScript tests both read, or leave a comment at each
copy that names the other: "when you change this, also change X".

**The why lives next to the code.** Comment why non-obvious code is the way it is, not what it
does; a requirement that sounds wrong gets its reason in the test's description.

### Tests

**Shape code for cheap tests.** Move logic where fast tests reach it, e.g. a view's
condition into a helper, and test its cases there. Test each behavior once, at the cheapest
level, with a few end-to-end tests for the main flows that touch every screen.

**Keep tests plain.** Prefer isolated setup per test, so each one reads on its own, even at
the cost of more duplication than app code would accept; repeated steps go into a plain
helper whose arguments show what differs. Reuse in tests is fine, but stays simpler than in
app code: e.g. RSpec shared examples on `subject` are fine, a shared group with three
parameters and metaprogramming is too much. Share setup only where isolated setup gets too
complicated or expensive, in the narrowest scope.

**Prefer real objects over mocks.** Use real objects by default, so tests check what really
runs. Mocks have honest uses, e.g. legacy code, not repeating permutations already tested
elsewhere, determinism, provoking an exotic failure, or side effects like sending mail.
Remote services need judgement: mock the calling method, mock the network, or connect to the
real thing.

**Test effort follows risk.** Test most deeply where a bug would hurt most, and where a
future change could most easily cause one: put stress on cases a refactoring could break,
even when the current code is safe. Don't test every combination where neither is high.

### Changing existing code

**Fix at the source.** Fix the concept underneath where the problem starts, not downstream
compensation or a global mechanism switched off for one case. Fix quirks instead of
documenting them, and argue from the sane design, not from how the code works today.
Reaching beyond the task for this is wanted; when the fix would dwarf the task, propose it.

**Reshape existing code so new behavior fits in compactly.** Code grows in proportion to the
behavior it adds, and even an ambitious requirement gets its most compact build. Often that
means reshaping first: generalize, or find a representation that makes special cases
disappear. E.g. code for one account owner, with special handling for a missing owner, now
needs secondary owners: make every operation work on a list of owners, and any number works,
with "no owner" just an empty list. Remove what stands in the way of the change without
earning its place, like handling for theoretical edge cases, even when that changes
behavior, after weighing its impact.
