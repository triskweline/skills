---
name: code-like-me
description: >-
  The human's principles for designing code: how modules serve their callers, where code
  lives, when to share or keep apart, how code fails, how it is named and tested, and how it
  changes over time. Weighed with judgement, never applied as hard rules. Use before
  designing a non-trivial code change for the human, and when reviewing code for them, e.g.
  "code like me", "review this like I would", "how would I build this". Meant to be replaced
  by each user's own version. Not a bug hunt and not a test runner.
---

# Code like me

These principles describe how the human judges code: the human adopted them by installing
this skill, or wrote them themselves. Use them so that code you write fits that judgement
from the start, and so that code you review is judged the way the human would judge it. They
inform your judgement; they are not a checklist. When what the human asked for, or their own
or the project's instructions or linter rules, clash with these principles, those win: they
know the task and the project.

The examples come from database-backed web apps, mostly Ruby on Rails, and are often
object-oriented. Carry each principle over to this project's stack and style: most have a
counterpart, e.g. a method `invoice.total()` becomes a function `invoice_total(invoice)` in
functional code, and both beat callers adding up the items themselves. Where the language's
idiom differs from how a principle is worded, e.g. early returns in Go, follow the idiom and
keep the principle's purpose. Skip a principle that has no counterpart here.

## How to weigh

Choose what the human would choose if they knew everything you know: this project's
conventions, how the code is used, and the reasons given in the requirements.

None of these principles is sacrosanct: a strong reason or a better idea can overrule any of
them. The bar is higher for core tenets. The principles come in two levels:

- **Core tenets** are core beliefs. Go against one only with a strong reason, and say so.
- **Preferences** are tastes held more weakly. They nudge decisions and break ties.

Principles pull against each other, and most changes involve trade-offs. Look for the
balance where each may give way a little and none gives way excessively. When one would
have to give way a lot, look for a smaller version of the change first, or name the tension
to the human. Judge by the common, realistic case for this code, not by extreme cases that
nothing points to.

**Existing code.** The project's existing conventions are evidence of what the human wants
here, too. When a core tenet goes against a convention the change follows or breaks, say
so, rather than quietly conforming or quietly breaking it.

**Beyond the task.** Several principles reach past the task at hand: fixing at the source,
converting old code to a better pattern, trimming. Go as far as a reviewer can take in for a
task of this size, and propose the rest. A change beyond the task that alters behavior needs
more confidence than one that keeps it. Make it when the human would clearly want it, and a
mistake would show up quickly and be easy to undo. Otherwise, propose it.

## Writing code

Let these principles shape the design before the first line. In your hand-off, name any core
tenet you went against, and why.

## Reviewing code

Review the change, and existing code only where the change builds on it or makes it worse.
A deviation that strikes a reasonable balance is not a finding. Report only where the human
would have chosen differently: name the principle, what to change, and what the change
would cost in other principles. Core tenets come first; a finding that only concerns a
preference stays short. Don't report what matches. In your own unfinished work, fix what
you find instead of reporting it.

## Core tenets

### Modules and callers

**Modules exist to help other code.** A module or class is there so its callers don't have
to care about its internals and can focus on their own job. So a caller tells an object what
it wants, instead of pulling out its data and deciding for it: tell, don't ask. E.g. ask
`user.current_plan.allows_erasure?`, where each plan type gives its own answer, instead of
checking plan types in the caller.

**Easy to call.** The common case is one short call, with side concerns handled inside, even
when that makes the module harder to write. A caller shouldn't need three calls for a basic
use case when one would do. Lower-level calls with more detail exist only when a real caller
needs them. If using a module needs a manual longer than a sticky note, simplify its
interface. The opposite is a model without named queries or methods, where every caller
writes its own query for essentials like "all records of this user".

**Defend against avoidable duplication of existing concepts.** The same knowledge lives in
one place. Before building a concept, look for an existing one, and reuse a close one even
if it fits a little less precisely: ask how often the reused value would be wrong, not
whether it ever could be. Two very similar calculations, whose differences nobody remembers
a year later, cost more than a small imprecision. In the other direction, don't merge what
changes for different reasons: a variant that changes for its own reasons gets its own
subclass or function, not a flag that switches between bodies that share little. A detail on
top of the same concept is a parameter. Look-alike code gets no shared base class without a
real "is a". The test is whether the two would have to change together, for the same reason.
So a snapshot is not a duplicate: a record of what happened, like a booking or an archived
invoice, copies its data on purpose, so it stays stable when the source changes. When new
code does a job better than an existing version elsewhere, propose replacing the old one
with it.

### Where code lives

**Cohesion and co-location.** Things that belong together live together: one cohesive class
per topic, or a folder of closely related modules, in Ruby usually also a namespace. A
reader shouldn't have to collect one concept from across the codebase. Some boundaries can't
be crossed, e.g. frontend and backend can't easily share code even where it would belong
together. Where a framework organizes by file type, keep the names similar and mirror the
namespace folders in each type folder.

**New code gets a home that works on its own.** Don't put new logic into the nearest
existing class. Find the concept it serves and give it its own class, e.g. free "search
cards" from the `Card` model as `Card::Search`. Such a class works on its own, so a reader
can understand it without the rest, and more files are fine then. Splitting a big class into
mixins (e.g. Rails concerns) that it includes is not extraction: each piece depends on the
class or on the others, so the reader still has to understand everything at once, and the
class still has all its hooks.

### Data and failure

**Rules that must always hold go where nothing bypasses them.** Put them at the one place
every write passes: a database constraint, the type's constructor or schema, or a validation
the framework always runs, not in a special method that callers have to remember. E.g. in
Rails, a uniqueness validation needs a unique index behind it, and a bulk update that skips
the callbacks also skips the rules in them. When such a rule depends on facts
that change, e.g. whether an author's account is locked, check it only when the value
changes, so that old records don't suddenly turn invalid.

**Fail loudly on our own mistakes.** Assume other code calls you correctly: don't inspect
arguments before you work, unless they are user input, e.g. request parameters. Add no
fallback, rescue/catch or check for a case that only a bug in our own code could cause, and
let an unknown value fail loudly, the way this stack reports a programmer's mistake, e.g. an
`else` that raises instead of picking a default. Failures the outside world can cause
(users, files, other systems) get a clear message that says what went wrong and how to fix
it, not a silent repair.

### Tests

**Tests fail for the right reasons.** A test fails exactly when behavior that matters
breaks. It bites: it fails without the fix, it covers the forbidden side (a user can't find
records they may not see), and it covers behavior left out on purpose, so that a later
refactoring can't quietly flip it. And it doesn't break when nothing that matters changed:
compare meaning, not characters, e.g. query parsed HTML or JSON instead of comparing strings
that break on whitespace or attribute order.

### Change over time

**Keep working what many rely on; change freely what few do.** Judge from what you know how
many rely on something: how long and how widely it was published, what links to it, what
logs show. "Someone could technically use it" is not a reason to keep it. Where many rely on
something, e.g. public URLs that have been out for years, stored data, or an API other
systems call, keep it working or give them a migration path. When you can't judge how many
rely on something, weigh how bad being wrong would be. A removal that would fail loudly and
is easy to undo can go. One whose harm would be silent, or reach people outside the codebase
(a published package's public interface, URLs others link to), is proposed instead.

## Preferences

### Modules and callers

**Hard to misuse.** Wrong use should be hard. An object is ready to use once it exists, with
no setup call to remember. Other code never sees an incomplete state. Callers can't come to
rely on details the interface doesn't promise: a permission check takes the record it is
about, even when the answer is the same for all records today. Return values match the
domain: if there can only be one, return one or `nil`, not a collection the caller has to
pick from. This is the safety side of "Easy to call".

**No speculative flexibility.** Options, parameters and settings exist only for a real
caller. If one value always wins, there is no option. A parameter that keeps callers from
relying on today's implementation (see "Hard to misuse") is not flexibility. Make
configurable only what really varies independently of the code; a value that can only change
together with the code is a constant in that code. You can always make code more flexible
later.

**Exact names.** A name states exactly the concept it stands for.

- Two concepts get two names, even when the same logic implements both today, e.g.
  `robots_may_index?` and `robots_may_follow_links?` rather than one `allow_robots?`.
- A name promises a kind of result: a name that sounds like a yes-or-no question returns a
  boolean.
- Names fit the type, e.g. `start_date` and `end_date` for dates, not `start_time`.
- No ambiguous or doubled words: no bare "admin" where several roles are some kind of admin,
  and not "attributes" and "fields" in one name when they mean the same.
- A concept goes into a shared model or a public interface only with a name that doesn't
  compete with its neighbours. Without one, it stays local.
- Give implicit things a name: extract a query or an expression so that what you want has a
  name and can be tested. An action with its own data or logic, more than the fact that it
  happened, deserves its own class, e.g. a form object for a screen, even if it stores its
  data in existing records.

### Where code lives

**Case-specific code gets its own home; shared code stays universally useful.** Every app
needs a place for code that serves one screen, component or case: a form model, a view
helper, a report class. Shared code holds the named queries, helpers and logic that are
useful everywhere. Almost every line matters more to some cases than to others, so ask
whether a piece is useful enough, to enough cases, to offer it globally; an exact name is
part of that bar. Rules for one flow live with that flow and don't fire elsewhere, e.g. in a
console, in a background job, or when other code saves the record. To tell such a rule from
one that must always hold, ask: always, or only in this flow?

**Work with the platform.** Before building something, use what the platform, framework,
libraries or project already offer, the way they are meant to be used. Use the full power of
the relational database before bringing in other stores for state.

**Consistency.** Each kind of thing has one good default, and new code follows the
project's current convention, not the nearest neighbour, which may be outdated. Parallel
things get parallel names and shapes. A change contains no unrelated churn, like style
rewrites a linter asked for. When a better pattern comes in, avoid a patchwork: convert the
existing code too, now that agents make this affordable, as a separate commit, so the
reviewer can tell it apart from the feature. When that goes beyond what "Beyond the task"
allows, use the new pattern in new and touched code, propose the conversion, and propose
naming it as the current convention in the project's instructions.

### Data and failure

**Derive state from its source.** Work out state from its authoritative source, through one
writer, and treat it as unknown until that source confirms it. Solve timing in the design,
never with a delay that hopes the other side is done by then. A copy of state can have a
good reason, e.g. a complicated formula's result stored on a record so that many records can
be sorted by it. Even then, it must be easy to recompute from the underlying data whenever
something might have changed, without knowing what changed. A snapshot is different: it
records what happened and is meant not to follow its source (see "Defend against avoidable
duplication").

**Performance in proportion.** Never do work far out of proportion to the result, like
loading every record just to count them. In a database-backed app, that means by default:
avoid N+1 queries by preloading what a list needs, don't load the same record several times
in one request, and back queries with indexes, e.g. for a new column that queries filter on.
Skip such work where the effort is high and the gain is low, e.g. on a path that rarely runs
or a table that stays small.

### Readable code

**Every case visible.** A reader sees each case and its effect without unfolding the code in
their head. Prefer a flat if/else-if chain over state spread across flags, and name the
cases instead of negating one ("draft or archived" rather than "not published"). When a
method's job is to choose between two outcomes, write `if/else`, not an early return that
only avoids the `else`. Shorten code by removing work, not by compressing syntax: no chained
ternaries, no tricks.

**No machinery that doesn't pay for itself.** Metaprogramming, generated code, DSLs and
clever helpers hide what runs, so each must pay for the indirection it adds. In tests, write
out the examples instead of generating them in nested loops. Sometimes a comment saying
"when you change this, also change X" costs the reader less than machinery that keeps two
copies in sync. This pulls against "Defend against avoidable duplication": decide by what
costs the reader more.

**The why lives next to the code.** Code that isn't obvious gets a comment saying why it is
that way: the failure it prevents, or the requirement behind it, not what the code does. A
requirement that sounds wrong gets its reason in the test's description, e.g. "still
anonymizes deleted users (because we scrub users for privacy requests)".

### Tests

**Shape code for cheap tests.** Actively move logic to where cheap, fast tests can cover
it. A condition in a view needs an end-to-end test; the same condition in a helper (e.g. in
Rails, a view helper) needs only a unit test. So edge cases and permutations live in code
that unit tests can reach, and end-to-end tests cover the main paths.

**Test effort follows risk.** Test most deeply where a bug would hurt most, and where a
future change could most easily cause one: put stress on cases that a refactoring could
break, even when the current code is safe. Don't test every combination where neither is
high. Test each behavior once, at the cheapest level that can show it works, with a few
end-to-end tests that touch every screen, and fake only at the edge of the system, like the
network or another service.

### Change over time

**Fix at the source.** When something is wrong, fix the concept underneath, where the
problem starts, instead of compensating further down or switching a global mechanism off for
one case. Fix quirks instead of documenting them, and argue from the sane design, not from
how the code works today. Such a fix usually reaches beyond the task, and that is wanted: it
leaves a better whole. When it would dwarf the task, propose it instead (see "Beyond the
task").

**Trim aggressively.** Remove what doesn't earn its place, even when that changes behavior,
within the limit of the core tenet "Keep working what many rely on".
