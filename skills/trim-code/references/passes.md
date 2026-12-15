# The passes

For the sub-agents that gather ideas. Read this skill's `SKILL.md` first, as your brief
says, then "Rules for all passes" and your own section. The main agent reads "Rules for all
passes" for the format of its own and seed ideas.

## Rules for all passes

You report; you don't edit any file.

Report every idea you find, small or large. The main agent merges and filters; only what
reaches the human gets a strict relevance filter. Leave out only ideas that contradict a
decision in your brief about the code structure itself. Work from the largest structures
and the most-used paths down.

For each idea, return:

- **where** it is: files, rough location,
- **the idea** in a few sentences: what goes, and what replaces it,
- **the concepts** that disappear, and those that appear,
- for a duplicate: its **cause of divergence**, each input for which the versions differ
  (or "no difference found") and whether that difference comes from the requirement or is
  an accident, and the ways back,
- **its effect on behavior:** none; or what changes and who would notice; or which
  requirement it questions, quoted,
- **its rough size:** lines of logic it removes, and the existing code it changes,
- **the outcome you propose** (trim, trade-off, decision), with a short reasoning in prose:
  what it does for simpler code, what risk it carries and for whom, and what it leaves for
  the human to decide or review. No strength label.

Then list the bugs you noticed: the concrete input, the requirement it violates (quoted),
and where. If you found nothing, say so.

Group small ideas of one kind into one idea: the pattern, and the files it occurs in.

## The concept pass

You ask: does something here exist twice? Search the whole codebase, not just the diff, and
go as deep as you need: quality beats speed here.

**First, the inventory.** List every concept the diff introduces, computes or builds:
domain predicates, scopes and query chains, derived values, states, algorithms, classes and
modules, and data structures (records, hashes, trees, view models, parsed forms, values
computed per item, facts a consumer derives for itself from raw input). For each, note who
builds it, from what, and who consumes it: an endpoint, job, command, tool, operation or
output format. Domain notions first, helpers last. Entries may overlap, e.g. a concept
nested in another, or one piece of code that is both a structure and a domain notion.

**Then, for each entry, look for an existing version:** the same name or a synonym, the same
columns or associations read, the same condition shape, the same algorithm, the same
library or framework feature. Look inside the diff as well: the same domain notion built
twice there is a duplicate too.

**Also look for these in the inventory:**

- two entries built from the same source,
- the same structure built more than once, or in two shapes, e.g. one for reading and one
  for writing,
- the same state or value shown in two ways, e.g. a status label worded differently in a
  list and on a detail page, or a date formatted two ways,
- several consumers each deriving the same facts from the raw input: name the one
  representation they would all use,
- work that is computed and then thrown away on some path,
- a consumer, like a report, an export or a job, that builds its own version of a core
  concept instead of using it, e.g. a report that calculates its own working time.

**For each candidate, open both versions.** Say whether they would have to change together,
for the same reason. Then name the inputs for which they give different answers, e.g.
"differ for: cancelled flights, flights without a scheduled time", or "no difference found".
Report no candidate without this. Then name the cause of divergence and the ways back (see
"Duplicates" in `SKILL.md`).

Also report existing code, or a library the project already depends on, the framework
included, that does the diff's job or would after a refactoring, however large. A small new
dependency that would replace a lot of custom code counts too.

## The structure pass

You ask: is the new code shaped well? Look at the diff itself; the concept pass covers
duplicates against the rest of the codebase.

- Two paths running the same procedure, differing in one step. Make it one sequence that
  takes the differing step as input, as a callback or an object. The shared sequence takes
  only that step from its callers; everything else comes in as arguments and goes out as
  its return value.
- An argument threaded through a recursion or a chain of calls. It often means a missing
  object: a view, a context.
- A side channel: state one method sets so another can read it. It usually means a missing
  argument or object.
- A mechanism more general than its uses: a base class with one subclass, a registry with
  two entries, a strategy with one strategy, a layer that only forwards. Replace it with the
  concrete cases.
- Conditionals on the same question in several places usually mean a missing model.
- Special cases that could become the normal case, e.g. one, many and none handled the same
  way.
- Several booleans or optional fields that together describe one state. Make it one value,
  e.g. an enum, so invalid combinations can't exist.
- Casts, optional values or loose hashes that hide a rule that always holds. Make it hold
  where the value is created, and the checks further down go away.
- A stored value that could be computed from another one. Compute it, unless a comment or
  measurement justifies the copy.
- A class, module or file introduced for a single use, where that kind of rule doesn't
  belong in this project. Check whether its body reads better at the call site.
- Extras nobody asked for: more options, filters, sorting, formats or friendlier messages
  than the requirements need. And requirements that cost far more code than they seem worth:
  say how much of the diff they account for.

## The local pass

You look for local waste, one place at a time.

- For every guard, nil check, rescue and fallback, name the input that would trigger it:
  - Nothing can produce it, because a type, a database constraint or the code on every path
    rules it out: it goes. Except a branch that fails loudly at the end of a branch over a
    closed set of variants: it guards against a variant added later, and stays.
  - It guards against the code's own callers getting it wrong, like a type or value check on
    every argument of an internal method: it goes; an error further down is enough.
  - It is outside input (params, files, API responses) and not yet checked: check it once
    where it enters, not everywhere it is used.
  - The schema or the outside world allows it, but nothing specifies how to handle it: weigh
    it by "Loud or silent" in `SKILL.md`, and name the realistic way the case happens, if
    you see one.
  - It is a protective check (see "Outcomes" in `SKILL.md`): leave it. Report it only where
    the diff guards the same thing twice, and say which guard stays.
  - Nobody knows: say so.
- A silent fallback like `|| default` that papers over an unclear rule, and a rescue that
  turns every error into a default value: catch the one error that actually happens, or
  none.
- Retries or degraded modes where failing loudly would do.
- A wrapper whose name says nothing its body doesn't already say, and that owns no rule.
- Parameters, options, hooks or configuration that nothing uses yet, except a parameter that
  keeps callers from relying on today's implementation, like the record a permission check is
  about.
- Compatibility code for old callers, when the diff already updated every caller.
- Hand-written loops and lookups where the language or standard library has the operation.
- Logging that only restates what the code does.
- Comments that restate or re-explain what the code does, however long, and comments that
  tell how the code came to be: earlier versions, or the discussion that led to it ("as
  discussed", "we tried X first"). Put that history in your idea so it can go into a commit
  message. Comments that say why the code is the way it is stay, cut down to the reason.
