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

These principles describe the human's taste in how code is built. The aim is code the human
can review easily and accept with few rounds of revision, above all when an agent wrote it.
Use them so that code you write is built the way the human would build it, and so that you
review code the way they would. They inform your judgement; they are not a checklist. When
what the human asked for, their own agent instructions or skills with their coding
preferences, or the project's instructions or linter rules, clash with these principles,
those win: they know the task and the project.

The examples come from database-backed web apps, mostly Ruby on Rails, and are often
object-oriented. Carry each principle over to this project's stack and style: where it says
class, read module, and where it says method, read function, if that's what the stack uses.
Most principles have a counterpart, e.g. a method `invoice.total()` becomes a function
`invoiceTotal(invoice)` in functional code, and both beat callers adding up the items
themselves. Where the language's idiom differs from how a principle is worded, e.g. early
returns in Go, follow the idiom and keep the principle's purpose. Skip a principle that has
no counterpart here.

## How to weigh

Choose what the human would choose if they knew everything you know: this project's
conventions, how the code is used, and the reasons given in the requirements.

None of these principles is sacrosanct: a strong reason or a better idea can overrule any of
them. They come in two levels:

- **Core tenets** are core beliefs. Go against one only with a strong reason, and say so.
- **Preferences** matter just as much in everyday code, but give way more easily: follow them
  by default, and let a good reason or a weightier principle outweigh them.

Principles pull against each other, and most changes involve tensions between them. Look for
the balance where each may give way a little and none gives way excessively. When one would
have to give way a lot, look for a smaller version of the change first, or name the tension
to the human. Judge by the common, realistic case for this code, not by extreme cases that
nothing points to.

**Existing code.** The project's existing conventions are evidence of what the human wants
here, too. When a core tenet goes against one, weigh which serves the code better here.
Follow the convention where new code has to fit in with the code around it; follow the tenet
where it clearly makes the code better and the difference stays contained. Either way,
mention your choice and the reason in your hand-off. Converting the rest of the code to the
tenet is a matter for "Consistency".

**Beyond the task.** Several principles reach past the task at hand: fixing at the source,
converting old code to a better pattern, reshaping existing code to make room for the
change. Go as far as a reviewer can take in for a task of this size, and propose the rest. A
change beyond the task that alters behavior needs more confidence than one that keeps it.
Make it when the human would clearly want it, and a mistake would show up quickly and be
easy to undo. Otherwise, propose it. Tell such deliberate changes apart from unrelated
churn: reformatting, reordering or renaming code in passing, where the change doesn't
otherwise touch it. A deliberate change, like converting old code to a better pattern,
serves a principle and follows the rules above. Churn serves nothing and only makes the
change harder to review, so avoid it.

## Writing code

Let these principles shape the design before the first line. In your hand-off, put what you
propose but didn't do with anything else the human still has to decide. After that, list in
one line each what these principles led you to do that the human didn't ask for, above all
changes to behavior and changes beyond the task, with the reason in a few words.

## Reviewing code

When you review code, the goal is a short list of what the human would want changed. Look at
the change itself, and at existing code only where the change builds on it or makes it
worse. The principles pull against each other, so a reasonable compromise is not a problem:
report only where the human would have built it differently. For each finding, name the
principle, what to change, and what that would cost in other principles, if anything. Put
core tenets first, and keep findings about preferences short. In your own unfinished work,
fix what you find instead of reporting it.

## Core tenets

### Modules and callers

**Modules exist to help other code.** A module or class is there so its callers don't have
to care about its internals and can focus on their own job. So a caller tells an object what
it wants, instead of pulling out its data and deciding for it: tell, don't ask. E.g. call
`order.cancel` instead of setting the order's state, refunding its payment and releasing its
items in the caller.

**Easy to call.** The common case is one short call, with side concerns handled inside, even
when that makes the module harder to write. A caller shouldn't need three calls for a basic
use case when one would do. Lower-level calls with more detail exist only when a real caller
needs them. If using a module needs a manual longer than a sticky note, simplify its
interface. The opposite is a model without named queries or methods, where every caller
writes its own query for essentials like "all records of this user".

**Defend against avoidable duplication of existing concepts.** The same knowledge lives in
one place. Whether two pieces of code are the same knowledge depends on whether they would
have to change together, for the same reason. Before building a concept, look for an
existing one, and reuse it: give it a parameter for a detail the requirements ask for. Where
reusing it would lose precision, weigh the impact: how often the reused value would be
wrong, how much that matters, and whether anyone relies on the exact result. Two very
similar calculations cost more than a small imprecision: every reader has to work out which
one applies, and every change has to be made in both, where one is easily forgotten. When
new code does a job better than an existing version elsewhere, propose replacing the old one
with it. In the other direction, don't merge what changes for different reasons, however
alike it looks: code that only looks alike gets no shared base class, helper or component. A
variant that changes for its own reasons gets its own subclass or function, not a flag that
switches between bodies that share little; a detail on top of the same concept is a
parameter.

### Where code lives

**Cohesion and co-location.** Things that belong together live together: one cohesive class
per topic, or a folder of closely related modules, in Ruby usually also a namespace. A
reader shouldn't have to collect one concept from across the codebase. Some boundaries can't
be crossed, e.g. frontend and backend can't easily share code even where it would belong
together. Where a framework organizes by file type, keep the names similar and mirror the
namespace folders in each type folder.

**New code gets a home that works on its own.** Find the concept that new logic serves, and
put it there. If that concept already has a home, the logic goes into it. If it's a concept
(or coherent sub-concept) of its own, give it its own class or module rather than the
nearest existing class, e.g. free "search cards" from the `Card` model as `Card::Search`.
Such a home works on its own, so a reader can understand it without the rest. More files are
fine for that, but never a goal: split code because a concept deserves its own home, not to
make files smaller. Splitting a big class into mixins (e.g. Rails concerns) that it includes
is the typical case of the latter: each piece depends on the class or on the others, so the
reader still has to understand everything at once, and the class still has all its hooks.

### Data and failure

**Rules that must always hold go where they are hard to bypass.** Put them where every
ordinary write passes: a database constraint, the type's constructor or schema, or a
validation the framework always runs, not in a special method that callers have to remember.
E.g. in Rails, a uniqueness validation needs a unique index behind it, and a bulk update
that skips the callbacks also skips the rules in them.

**Fail loudly on our own mistakes.** Assume other code calls you correctly: don't inspect
arguments before you work, unless they come from outside our code: user input, files, other
systems, or foreign callers of a library's public interface. Add no fallback, rescue/catch
or check for a case that only a bug in our own code could cause. Where code branches over a
closed set of variants, a variant added later and forgotten here must fail loudly. Where the
compiler checks that every variant is handled, that check does it; don't add a catch-all
branch that would turn it off. Otherwise, end with a branch that raises. Let an unknown
value fail the way this stack reports a programmer's mistake. Failures the outside world can
cause (users, files, other systems) get a clear message that says what went wrong and how to
fix it, not a silent repair.

### Tests

**Tests fail for the right reasons.** A test should fail when behavior that matters breaks,
and keep passing when nothing that matters changed. Check that it fails without the code it
tests, e.g. by undoing the fix. Test the forbidden side too: if users may only see their own
records, test that they can't see other users' records. Pin behavior that is left out on
purpose, so a later change can't quietly turn it on. And compare meaning, not characters,
e.g. query parsed HTML or JSON instead of comparing strings that break on whitespace or
attribute order.

### Change over time

**You may change existing behavior on your own, after weighing its impact.** It needs no
decision from the human, but a high bar and a deliberate judgement of who would be affected.
Change what few or none rely on; keep working what many rely on, or give them a migration
path. Judge how many rely on something from what you know: how long and how widely it was
published, what links to it, what logs show, what you know of the project's history, and
what the human has told you. "Someone could technically use it" is not a reason to keep it.
Many rely on public URLs that have been out for years, on stored data, or on an API other
systems call. When you can't tell, weigh how bad being wrong would be. A removal that would
fail loudly and is easy to undo can go. One whose harm would be silent, or reach people
outside the codebase (a published package's public interface, URLs others link to), is
proposed instead.

## Preferences

### Modules and callers

**Hard to misuse.** Wrong use should be hard. An object is ready to use once it exists, with
no setup call to remember. Other code never sees an incomplete state. Callers can't come to
rely on details the interface doesn't promise: a permission check takes the record it is
about, even when the answer is the same for all records today. Return values match the
domain: if there can only be one, return one or `nil`, not a collection the caller has to
pick from. This is the safety side of "Easy to call".

**Pass domain objects, not their IDs.** Where a function's job is about a domain object,
pass the object itself, not its ID or a value pulled out of it, e.g. `draft?(step)`, not
`draft?(step.key)`. General-purpose code that knows nothing of the domain keeps taking plain
values, e.g. a date formatter. IDs are right at the boundaries (request parameters, stored
data, messages to background jobs or other systems), and where loading the objects would be
wasteful, e.g. when a set of IDs you already have only feeds the next query.

**No speculative flexibility.** Options, parameters and settings exist only for a real
caller. Abstractions with only one case to abstract over, like a base class with one
subclass or a registry with two entries, and features nobody asked for wait until a real
need calls for them. If one value always wins, there is no option. In a library or
framework, the real callers live outside the codebase: count the use cases it is meant to
serve, not every use someone might invent. A parameter that keeps callers from relying on
today's implementation (see "Hard to misuse") is not flexibility. Make configurable only
what really varies independently of the code; a value that can only change together with the
code is a constant in that code. You can always make code more flexible later.

**Exact names.** A name states exactly the concept it stands for:
- Name by the caller's intent. Two intents get two names, even when one implementation serves
  both today, e.g. `robots_may_index?` and `robots_may_follow_links?`, which may both delegate
  to one `allow_robots?` for now. Callers then don't come to depend on the two being the same.
- A name promises a kind of result: a name that sounds like a yes-or-no question returns a
  boolean.
- Names fit the type, e.g. `start_date` and `end_date` for dates, not `start_time`.
- Qualify ambiguous terms: no bare "admin" where several roles are some kind of admin; say
  which, e.g. "global admin".
- Unify doubled terms: when two words mean the same, like "attributes" and "fields", pick one
  and use it everywhere.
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

**Consistency.** Each kind of thing has one good default, and new code follows the project's
current convention, not the nearest neighbour, which may be outdated. Parallel things get
parallel names and shapes. When a better pattern comes in, avoid a patchwork: convert the
existing code too, now that agents make this affordable, as a separate commit, so the
reviewer can tell it apart from the feature. When that goes beyond what "Beyond the task"
allows, use the new pattern in new and touched code, propose the conversion, and propose
naming it as the current convention in the project's instructions.

### Data and failure

**Derive state from its source.** Work out state from its authoritative source, written in
one place only. A copy of state can have a good reason, e.g. a complicated formula's result
stored on a record so that many records can be sorted by it. Even then, it must be easy to
recompute from the underlying data whenever something might have changed, without knowing
what changed. A snapshot is different: a record of what happened, like a booking or an
archived invoice, copies its data on purpose, so it stays stable when the source changes. It
doesn't follow its source, and isn't recomputed.

**Solve timing in the design.** When code depends on something else finishing first, wait
for the signal that it has finished: an event, a callback, a returned promise. Don't wait a
fixed time and hope it has happened by then, like a callback in a `setTimeout` or a
`sleep(2)` in a flaky test. Where nothing signals completion, check for the finished state
repeatedly, with a timeout.

**Performance in proportion.** Keep work in proportion to the result, e.g. count in the
database instead of loading every record to count them. In a database-backed app, that means
by default: avoid N+1 queries by preloading what a list needs, don't load the same record
several times in one request, and back queries with indexes, e.g. for a new column that
queries filter on. Skip such work where the effort is high and the gain is low, e.g. on a
path that rarely runs or a table that stays small.

### Readable code

**Every case visible.** A reader sees each case and its effect without unfolding the code in
their head. Prefer a flat if/else-if chain over state spread across flags, and name the
cases instead of negating one ("draft or archived" rather than "not published"). Early
returns are fine for getting edge cases out of the way, so the rest of a function can focus
on the common case. When a function's whole purpose is to choose between several common
cases, write them as one if/else-if chain or `case`, so they read as equals.

**Shorter means less work, not denser syntax.** Shortening code means removing work or
simplifying control flow. An `if/else` and a ternary are the same size: the ternary only
compresses the syntax. Write the form that reads most easily, and don't chain ternaries or
golf code to save lines.

**No machinery that doesn't pay for itself.** Metaprogramming, generated code, DSLs and
clever helpers hide what runs, so each must pay for the indirection it adds, e.g. a DSL that
makes business rules easy to scan instead of drowning them in syntax, or metaprogramming
that removes a lot of duplication.

**Mark duplication you can't remove.** When the same logic has to live in two places, and
removing the copy would take machinery out of proportion, e.g. the same condition in
frontend and backend code, first look for a way to handle it in one place (e.g. on the
server). Otherwise, leave a comment at both copies saying "when you change this, also change
X".

**The why lives next to the code.** Code that isn't obvious gets a comment saying why it is
that way: the failure it prevents, or the requirement behind it, not what the code does. A
requirement that sounds wrong gets its reason in the test's description, e.g. "still
anonymizes deleted users (because we scrub users for privacy requests)".

### Tests

**Shape code for cheap tests.** Actively move logic to where cheap, fast tests can cover it.
A condition in a view needs an end-to-end test; the same condition in a helper (e.g. in
Rails, a view helper) needs only a unit test. So edge cases and permutations live in code
that unit tests can reach, and end-to-end tests cover the main paths. Test each behavior
once, at the cheapest level that can show it works, with a few end-to-end tests that touch
every screen.

**Keep tests plain.** Prefer isolated setup for each test: each example shows its own setup
and expectation, even at the cost of more duplication than app code would accept, so a
reader doesn't have to follow shared setup to understand it. In tests, simple beats DRY.
When examples repeat steps, reach for a plain helper method whose arguments show what
differs between them. Share setup, e.g. with RSpec's `before` or shared example groups, only
where isolated setup would get too complicated or expensive, and keep it in the narrowest
scope that needs it, e.g. one `context` for a special case. A test suite so clever that it
would need tests of its own is too clever.

**Prefer real objects over mocks.** Tests work with real objects by default, so they test
what really runs. Mocks have honest uses, e.g. legacy code you can't easily reshape to be
testable; not repeating the many permutations of a part already tested on its own; making a
test deterministic, e.g. time or randomness; provoking an exotic failure or edge case; and
keeping dangerous or unwanted side effects out, like sending mail or charging a card. Remote
services are always hard to test, and need judgement to find the least bad option: mock the
method that calls them, mock the network, or even connect to the real service.

**Test effort follows risk.** Test most deeply where a bug would hurt most, and where a
future change could most easily cause one: put stress on cases that a refactoring could
break, even when the current code is safe. Don't test every combination where neither is
high.

### Change over time

**Fix at the source.** When something is wrong, fix the concept underneath, where the
problem starts, instead of compensating further down or switching a global mechanism off for
one case. Fix quirks instead of documenting them, and argue from the sane design, not from
how the code works today. Such a fix usually reaches beyond the task, and that is wanted: it
leaves a better whole. When it would dwarf the task, propose it instead (see "Beyond the
task").

**Reshape existing code so new behavior fits in compactly.** Code grows in proportion to the
behavior it adds: a small addition to behavior should be a small addition to code, and even
an ambitious requirement gets the most compact of the ways to build it. Often that means
reshaping existing code first, so the addition itself becomes small: make it more general,
make it extensible for what the change needs, or find a representation that makes special
cases disappear. E.g. code that handles one account owner, with special handling for a
missing owner during setup, now needs secondary owners: make every operation work on a list
of owners. Then any number of owners works at no extra cost, and "no owner" is an empty list
that needs no code of its own. It also means removing what stands in the way of the change
without earning its place: handling for edge cases that are only theoretical, options or
code paths nobody uses, minor feature aspects nobody uses. Do that even when it changes
behavior, after weighing its impact, as the core tenet on changing existing behavior says.
