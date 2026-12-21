# Feedback on the skills from agents that used them

Collected verbatim from build agents' reports. Newest at the bottom.


## code-like-me · ambulance-2 · screening budget as a token bucket (Screening::Budget) · 2026-12-17

- "Max out the tools you already have" paid off twice: ActiveJob's `queue_with_priority` for ordering by urgency, and GoodJob's own `scheduled` scope when the self-review found that waiting runs counted due runs as ahead of them.
- Conflict with trim-code: "Don't rely on callers' discipline" said to keep a clamp in `Budget#time_until` that its one caller never needs; trim-code's "A guard against the code's own mistakes goes" says to remove it. Neither skill says which wins; the trim pass and the self-reviewer both sided with trim-code.
- Nothing in it covers time- or queue-based logic. The serious bug (a burst of 85 runs all scheduled ~20 hours out instead of one per 15 minutes) was a reasoning error about a realistic burst, caught only by the self-review. A line like "walk through the realistic extreme case (a burst, a backlog) before settling a design" might help.

## trim-code · ambulance-2 · screening budget as a token bucket (Screening::Budget) · 2026-12-17

- Worth running even on a ~60-line diff: it found a real pre-existing bug (GoodJob's concurrency retries counted as failed runs), wrong advice in a comment, and a stale comment. It missed the serious scheduling bug, which isn't its job.
- Heavy for a tiny diff: a sub-agent, `init`, and a snapshot per one-line comment fix. `check` then reported two trims as no longer undoable on their own only because a third touched the same line. Letting trivial trims (comments, reusing an existing scope) share one snapshot would cut the ceremony.
- `init` puts its run directory in the repository's `tmp/`. Fine where `tmp/` is gitignored, but it would clutter `git status` elsewhere.

## trim-code · makandra-cards · integration branch polish (revisions, card header, linked cards, deck header, bundle export, Integrations menu; 6 runs) · 2026-12-17

- Found real issues every time: an Enter-hijack bug in fence completion, a duplicated block-start regex with a bug, a re-tokenized HTML tree the parser already had, a double-click double-POST, view conditions replaceable by CSS sibling selectors, a hand-written atomic file replace (→ `File.atomic_write`). "Loud or silent" and "Defensive code" made outcomes quick to decide.
- A CSS trim was reported as "Effect on behavior: none" but broke the print layout (grid gutters stay between explicit tracks); only the later code-like-me review caught it. apply.md's evidence rule ("the test that pins each one down") doesn't cover markup/CSS. Suggested: "For CSS or markup, evidence is a rendered check of every affected media and breakpoint (screen sizes, print), not reasoning."
- A "behavior unchanged" controller trim (one call hoisted out of `respond_to`) changed a JSON request from 406 to a 302 redirect; CI caught it. Hoisting code across format branches is a behavior change more often than it looks.
- Changes to LLM prompt text: suggested treating them as silent by default, with the decision naming the evaluation that would settle it (the agent unified two prompt passages only after a re-run eval).
- Repeated by most runs: (a) "one fresh sub-agent may take all three passes for a small diff" needs a size rule (e.g. under ~500 changed lines, or mostly deletions); (b) the second-opinion agent for seed ideas is moot when there are no own/seed ideas or all were found by the passes, so say it can be skipped; (c) the report format (reply codes, "Nothing more is executed until then", emoji size bars) doesn't fit a sub-agent handing back to an orchestrating agent, which wants a compact list; one run replaced the emoji bars with "[size N]" because the user's memory says no emojis; (d) `check` flags trims as "cannot be undone on its own" after later self-review fixes touch the same lines, without naming which change; say to re-run `check` after the self-review and to name the conflicting change.
- Cost: four or five reference files to read before starting, even for diffs that ended in three comment fixes; snapshots per comment-only trim are ceremony (one shared snapshot would do).
- `trim-run.py after` should refuse to snapshot when a given test command fails (a Jasmine wrapper exited 0, so a failed run got snapshotted); `after` should accept a re-run for an amended idea explicitly; `init` puts its run dir under the repo's `tmp/` (say to check it's gitignored).

## code-like-me · makandra-cards · integration branch polish (same 6 runs) · 2026-12-17

- Worked as a lens: "a reasonable compromise between principles is not a finding" kept reviews short; it shaped real choices (a new EditIntent subclass instead of a flag, counts through the power, reusing existing link helpers, `File.atomic_write`, tick logic in a model for cheap tests, moving `exclude_from_robots` up). "One good way to do each thing" produced a useful finding (custom breakpoint map → plain media query).
- Mode gap, raised by every run: "Reviewing code, only when asked" vs. "In your own unfinished work, fix instead of reporting" doesn't cover (a) reviewing someone else's branch with permission to apply, or (b) reviewing your own finished change on request. Suggested: "When asked to review a finished change (yours or another's) with permission to apply, fix clear findings and report only what you left open."
- All examples are backend. For a CSS- and view-heavy change few principles applied directly. Suggested a frontend example under "Max out the tools you already have": "a CSS rule (`:first-child`, sibling selectors, grid gap) instead of view conditions or per-breakpoint margins".
- A reviewer flagged a deviation that the human had explicitly decided earlier (a 420px breakpoint). Suggested: "check the brief or decision record before flagging a deviation."
- Overlap with trim-code's "Concepts" section is almost word for word; unclear which wording wins where they differ. Loading it twice (before design and again for review) adds nothing; say one load per conversation is enough.
- Possible addition (or AGENTS.md): prompt text an LLM executes counts as code for the duplication principle, but behavior changes there are silent and need an evaluation, not a spec.

## build-alone · makandra-cards · integration branch polish (deck header, bundle export, linked cards, LLM provider switch) · 2026-12-18

- "Treat requirements as complete" plus skipping preparation worked well for sub-agents briefed by an orchestrator; the order build → trim → checks → self-review was clear.
- Its "Run all checks" step (/pass-all-checks) conflicts with a brief that hands the full suite to the caller (CI); suggested: "if the brief hands the full suite to the caller, skip /pass-all-checks and list what CI must run."
- "Ask now for the permissions you expect" has no headless variant; agents inferred that the brief replaces it. One agent refused to push despite the orchestrator relaying the human's session-wide push permission (correct by its rules, but the brief should say pushing is the orchestrator's job).
- The "notes for trimming" instruction sits mid-section and was forgotten until the trim step; suggested making "create the notes file now" the first action of "Implement…".
- Later review fixes often make applied trims impossible to undo on their own; the hand-off should say so (suggested line after "Point those locations out for a thorough human review in the hand-off.").
- Where code-like-me goes relative to trim and self-review is left to the agent; one run put it after trimming, another before design and again before review.

## trim-code — Holly (/home/henning/Projects/holly), terms acceptance (2026-12-21)

- On a well-shaped diff (~250 lines of app code) the run ended with four tiny trims (a stale comment, a defensive copy, an unused default, a duplicate comment) and one decision. Snapshots plus one commit per idea felt heavy at that size; a "batch small trims under one range code and one commit" hint for trivial ideas would fit (the range-code rule exists for snapshots, but the commit rule says "no two ideas share a commit").
- Two passes (concept, structure+local) disagreed on two ideas (a two-class registry over two one-method classes, a repeated view condition). "Unify knowledge, not shapes" settled both quickly as not pursued; that section paid off.
- Both passes flagged the same known, documented gap (old guests never accept the terms) as "not a bug". The report format has no place for "worth one line to the owner but no idea of yours"; I dropped it since the requirements doc already names it.

## code-like-me — Holly (/home/henning/Projects/holly), journey fixes (2026-12-21)

- Thirteen small, unrelated fixes from a click-through. "Fix at the source" paid off most: the "Missing host" mail bug became a thread-local WebContext plus Mailer#default_url_options instead of a retry, the white-on-white PDF arrow was traced to pseudo-elements escaping the paper theme's `*` rule, and the anchor offset became a root `scroll-padding-top` instead of more per-block margins.
- The duplication principle was the one I under-applied while working fast: the fresh Opus review caught a repeated "…, you included" suffix at five call sites, duplicated deadline color literals, and a regex copied from Markup.Escapes. A quick self-check before review ("did I write the same phrase, literal or pattern twice in this change?") would have caught all three.
- "Keep states and cases in plain sight" didn't warn about fall-through chains (`a || b || c`): hiding one notice on its page let the next one take its place. Suggested an example: "when you make one link of a fallback chain return nothing, check what the chain then falls through to".
- "Shape code for cheap tests" pushed CSS fixes toward specs that measure computed styles (getComputedStyle under emulated print media, getBoundingClientRect after an anchor jump). Those worked well. An example for frontend-only changes would help: "a CSS fix gets a JS spec that measures the computed style, run once without the fix to see it fail".
