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

## Ways to use this skill

**Writing code.** Let these principles shape the design before the first line. In your
hand-off, put what you propose with what the human still has to decide; then list, one line
each with a short reason, what the principles led you to do that wasn't asked for, above all
behavior changes.

**Reviewing code.** Aim for a short list of what the human would want changed. Review the
change, and existing code only where the change builds on it or makes it worse. A reasonable
compromise between principles is not a finding: report only where the human would have built
it differently. For each finding, name the principle, what to change, and its cost in other
principles, if any. Core tenets first; keep findings about preferences short. In your own
unfinished work, fix instead of reporting.

## Core tenets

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

**Modules exist to help other code.** A module exists so its callers can focus on their own
job without caring about its internals. So callers tell it what they want instead of pulling
out its data and deciding for it (tell, don't ask), e.g. `order.cancel` instead of setting
the state, refunding and releasing items in the caller.

**Easy to call.** The common case is one short call, with side concerns handled inside, even
when that makes the module harder to write; a caller shouldn't need three calls for a basic
use case when one would do. Lower-level calls exist only for real callers. If using a module
needs a manual longer than a sticky note, simplify its interface. The opposite is a model
without named queries, where every caller writes its own query for essentials.

**Reshape existing code so new behavior fits in compactly.** Code grows in proportion to the
behavior it adds, and even an ambitious requirement gets its most compact build. Often that
means reshaping first: generalize, or find a representation that makes special cases
disappear. E.g. code for one account owner, with special handling for a missing owner, now
needs secondary owners: make every operation work on a list of owners, and any number works,
with "no owner" just an empty list. Remove what stands in the way of the change without
earning its place, like handling for theoretical edge cases, even when that changes
behavior, after weighing its impact.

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

**Cohesion and co-location.** Things that belong together live together, in one class per
topic or a folder of closely related modules, so a reader needn't collect a concept from
across the codebase. Some boundaries can't be crossed, e.g. frontend and backend can't
easily share code. Where a framework organizes by file type, keep names similar and mirror
the folders.

**Fail loudly on our own mistakes.** Trust our own code: don't check arguments, add
fallbacks or rescue cases that only a bug of ours could cause. Check what comes from outside
(user input, files, other systems, foreign callers of a library's public interface), and
give its failures a message that says what went wrong and how to fix it, not a silent
repair. An optional parameter with a default is a design choice, not a fallback, e.g. an
index with optional `?query` and `?page`, and so is ignoring parameters the code doesn't
use. Input that's wrong gets an error, not a guess. Where code branches over a closed set of
variants, one added later and forgotten must fail loudly: through the compiler's
exhaustiveness check where there is one, otherwise through a final branch that raises.

**Don't rely on callers' discipline.** Callers will use your code in every way it allows, so
put what must always hold where they can't skip it. Rules and normalization go where every
ordinary write passes, like a database constraint, a constructor or a validation the
framework always runs, not in a special method callers have to remember, since they'll set
attributes directly. An object is fully usable once it exists, never half-initialized, and
needs no sequence of calls you don't enforce (like `setup` before `run`).

**Tests fail for the right reasons.** A good test fails when behavior that matters breaks,
and keeps passing when nothing that matters changed. See it fail without the code it tests.
Test the forbidden side too, e.g. that users can't see others' records, and pin behavior
left out on purpose. Compare meaning, not characters, e.g. query parsed HTML instead of
comparing strings.

**You may change existing behavior on your own, after weighing its impact.** It needs no
decision from the human, but a high bar. Change what few or none rely on; keep working, or
give a migration path to, what many rely on, like public URLs out for years, stored data, or
an API other systems call. Judge from what you know, including the project's history and
what the human has told you; "someone could technically use it" is no reason to keep it.
When you can't tell, a removal that would fail loudly and is easy to undo can go; one whose
harm would be silent or reach outside the codebase is proposed instead.

**Shape code for cheap tests.** Move logic where fast tests reach it, e.g. a view's
condition into a helper, and test its cases there. Test each behavior once, at the cheapest
level, with a few end-to-end tests for the main flows that touch every screen.

## Preferences

**Fix at the source.** Fix the concept underneath where the problem starts, instead of
compensating downstream or switching a global mechanism off for one case, e.g. normalize or
reject malformed data when it's written rather than cleaning it on every read, fix a race
rather than hiding it with a `sleep` or `setTimeout()`. Fix quirks instead of documenting
them, and argue from the sane design, not from how the code works today. Reaching beyond the
task for this is wanted; when the fix would dwarf the task, propose it.

**Exact names.** A name is a promise to every caller, so it states the concept, not the code
that happens to implement it today. Name by the caller's intent: two intents get two names
even when one implementation serves both, e.g. `robots_may_index?` and
`robots_may_follow_links?`, and qualify ambiguous terms ("project admin", not "admin", in an
app with multiple kinds of admins). Give implicit things a name: extract a query so it can
be named and tested, and give an action with its own data or logic its own class, like a
form object, even if it stores its data in existing records. A concept enters a shared model
only with a name that doesn't compete with its neighbours; otherwise it stays local.

**No speculative flexibility.** Options, parameters, abstractions with one case (a base
class with one subclass) and features nobody asked for wait for a real need. In a library,
the real callers live outside the codebase: count the use cases it is meant to serve. A
parameter that keeps callers from relying on today's implementation, like the record a
permission check is about, is not flexibility. Make configurable only what varies
independently of the code. You can always make code more flexible later.

**Keep states and cases in plain sight.** A reader should see each case and what it does
without unfolding the code in their head, and no combination of flags should be left
undefined. Instead of composing state from several flags, use one explicit state, as a
property or a state machine. Name cases positively, not as the negation of another ("draft
or archived", not "not published"), so a case added later doesn't slip silently into the
negation. Early returns are fine for getting edge cases out of the way, but `if/else` or
`case` are clearer when branching between several common cases.

**One good way to do each thing.** Follow a project pattern that's good enough, even where
you'd do it a little differently: two ways of doing one thing cost more than a minor gain.
But a substantial flaw doesn't get better by being copied; "it's done that way elsewhere"
justifies nothing. When a better pattern is worth it, convert the existing code too, in its
own commit, since agents make that affordable, or propose it where that's beyond the task.

**No machinery that doesn't pay for itself.** Metaprogramming, generated code, DSLs and
clever helpers hide what runs: a reader can't follow them, and a search for a method's name
finds nothing. So each must pay that back, e.g. a DSL that makes business rules vastly
easier to scan, or metaprogramming that removes a lot of duplication.

**Keep case-specific logic out of shared models.** Code and rules that serve one screen,
form or report live with it, e.g. in a form model or a report class, and don't fire
elsewhere, like in a background job or when other code saves the record. A shared model
offers only what's useful to many cases; "always, or only in this flow?" decides where a
rule goes.

**Keep tests plain.** Prefer isolated setup per test, so each one reads on its own, even at
the cost of more duplication than app code would accept; repeated steps go into a plain
helper whose arguments show what differs. Reuse in tests is fine, but stays simpler than in
app code: e.g. RSpec shared examples on `subject` are fine, a shared group with three
parameters and metaprogramming is too much. Share setup only where isolated setup gets too
complicated or expensive, in the narrowest scope.

**Test what a future change could break.** Beyond the cases the change itself needs, put
stress on the ones a later refactoring could easily break, even when today's code is safe,
e.g. that a search can't find records the user may not see. Test most deeply where a bug
would hurt most, like invoices more than reports, and leave out combinations where neither
risk is high.

**Copies of data stay recomputable.** Store a value derived from other data only for a good
reason, like a result to sort or filter by, and make it easy to recompute from its source
whenever something might have changed, without knowing what changed. A snapshot, like a
booking or an archived invoice, is different: it records what happened, copies its data on
purpose, and doesn't follow its source.

**Keep unavoidable duplicates in step.** When the same logic has to live in two places, e.g.
one condition in frontend and backend code, look for a simple way to handle it in one place,
e.g. on the server, not machinery like parsing one language's code in the other's tests.
Otherwise, run both copies against the same test cases where you can, e.g. one fixture file
that both test suites read, or leave a comment at each copy that names the other: "when you
change this, also change X".

**Shorter means less work, not denser syntax.** These principles push for less code, and the
cheap way to seem to obey is compressing syntax. Really shorter code does less: a step, a
branch or a concept fewer, or simpler control flow. The same work in fewer characters, like
a ternary instead of an `if/else` or a chain of one-liners, doesn't count as less, and it's
actively harmful: the reader still has to unpack all of it, now packed tighter, and its
cases get harder to see.

**Explain what looks wrong but isn't.** Such code gets a comment saying why, so nobody
"fixes" it later, e.g. a query that skips the cache because it must see fresh data, or a
cancellation form that works without signing in because consumer law requires it. In a test,
the non-obvious reason goes into its description, e.g. "still anonymizes deleted users
(because we scrub users for privacy requests)".

**Max out the tools you already have.** Before writing custom code, check whether the
language, framework, browser, database or an installed library already does it. E.g. use CSS
layout constraints instead of computed size formulas, or implement locks and pub/sub using
the existing relational database instead of integrating Redis.
