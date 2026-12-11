---
name: agree-on-everything
description: >-
  Resolves every detailed decision needed to implement a chosen approach to a software
  requirement, producing a plan an agent can execute without further questions. Walks through
  the future implementation, surfaces every decision, edge case and blocker, and settles each
  one with the user before any code is written. The input is a requirement whose approach is
  already settled. The output is a detailed implementation plan with no open questions. Use
  when the user says "let's plan this", "grill me on the requirements", "let's agree on
  everything", or wants to hash out, pin down, de-risk or stress-test a design.
---

# Agree on everything

The human wants to plan a major change that may affect many parts of the codebase.
Analyze the code base to discover any question, blocker or decision required to later implement the requirements autonomously without further human input.

To discover the required decisions, walk through the future implementation in your mind and imagine the required steps, such as:

- Changing models and classes that encapsulate business logic and guarantee data integrity
- Changing routes and controllers (that find and call the model)
- Changing the database schema
- Changing frontend screens (often involving view templates that render HTML, or JSON API endpoints)
- Reusing or changing the frontend component library (e.g. buttons, cards)
- Resolving tensions with existing functionality that would be affected by this change

Then talk to the human until you agree on every single decision.

## Dependency check

<!-- #region dependency-check -->

This skill uses other skills from triskweline/skills, listed in the table below. Your harness may announce only some of the installed skills to you, so check which of them are installed by looking in its standard skill locations. A skill you do not find there is missing.

If all are available, say nothing about it and go on. For each missing skill, say in one line that it is missing and what you use instead: another skill you have that fills the role, or that you do the step yourself. Then continue. Report each missing skill only once per conversation, even if this or another skill checks for it again. Where this skill's instructions name a missing skill, use your substitute for the rest of this run. Do not ask whether to install or what to substitute, and never install anything yourself.

<!-- #endregion -->

| Skill | Role in this skill |
| --- | --- |
| `/pick-battles` | Cuts a long list of decisions down to the ones that most need the human, when the human asks for it at the start. |
| `/build-alone` | Runs the autonomous implementation if the human asks for one at the end. |

## Simplifications

While you analyze, also look for requirement details that cost far more than they seem worth, because they force:

- a second version of something the codebase already has, e.g. a separate check whether a flight is late, because of one detail at the end of the requirement,
- a new mechanism, e.g. a new model, a new state or a background job,
- work far beyond the value the detail adds.

Such a detail is a **lever** when giving it up keeps a new concept from being added, or makes at least two other items unnecessary. Each lever is an item. Put up to about three of them into a first chapter named Simplifications, since they shape the other items. If no detail clears that bar, leave the chapter out.

A lever's item quotes the detail, says what it costs, and what giving it up would unlock: existing code to reuse, and the items that would become unnecessary. Its options are:

- drop the detail,
- where the detail would force a second version of something: reshape the existing version so it covers the detail too,
- build it as required.

Any decision, a lever's in particular, may change other open items: make them obsolete, rewrite their question, or add new items. A rewritten item keeps its code and gets a new title. Say so in one sentence right after the decision, e.g. "Since *2A (reuse the late check)*, **5 (delay threshold)** and **7 (threshold settings)** are obsolete, and **6 (delay notice)** now asks who gets the notice."

## Starting

Each question, blocker or decision you discovered is an item. Where decisions only arise if another item is decided a certain way, list one placeholder for them instead. Number the items. Open with the overview of the series that "Keeping the human oriented" prescribes for the start, and put the first item to the human in the same message.

When the list is long, add one line between the overview and the first item: "That's 14 decisions. Say **pick battles** if you want me to cut the list down first." If the human says so, use the `/pick-battles` skill, then go on here with all decisions. Record your choice as the decision for each one the human left to you, adding "left to me", so the plan has no open questions. Items shown only as information count as decided: "noted, no decision needed". Leave the titles out of the overview, since the human has just seen them, and don't offer the cut again.

## Items and codes

<!-- #region decision-model -->

The questions, decisions or findings you settle with the human are **items**. For each item, the human chooses among **options**. Items and options have codes, so the human can answer quickly with a code like `4B`.

**Item codes.** Number items in sequence: `1`, `2`, `3`. If discussion splits an item, number the parts `4.1`, `4.2`, and so on. The split item becomes a **group**: it keeps its code and title, but has no state of its own; its parts do. If the item was already decided, its own question becomes the first part, and you say so: *4B (local cache)* becomes *4.1B (local cache)*. Avoid going deeper than three levels, like `1.3.1`. If you feel the need to go deeper, ask once whether we're getting lost in details; if the discussion is still valuable, keep it under the current number. A new item that comes up during the discussion gets the next free number. Apart from that, an item keeps its number for good.

**Option codes.** An option's code is the item's code plus a letter: `4A`, `4B`, `4C`. The last option is always `X`, e.g. `4X`, for something else the human describes in prose. When an option is changed by small tweaks or additions, add a `+` and name the change in the title: *4B+ (invalidate on save)*. A new option that differs fundamentally from the existing ones gets `X` with a title if the human brought it up, e.g. *4X (trust the CSP)*, and the next free letter if you did, e.g. *4D (reload on focus)*. When `X` or the `+` code is already taken, use the next free letter, too. Codes use only digits, letters, `.` and `+`, never primes or accents like `4B′`: they are hard to type.

**Titles.** Whenever you mention an item or option by its code, add a short title in parentheses (two to four words) that lets the human recognize it: "So *14B (sanitize in helper)* or *14C (throw error)*? This also affects **13 (CSP rules)**." You may phrase the title to bring out what matters in the sentence. The only exceptions are places where the title or description already follows the code, like an item's headline or its list of options, and displays of progress that set their own format. Write an item's code and title in bold, e.g. **13 (CSP rules)**, and an option's in italics, e.g. *14B (sanitize in helper)*.

**No other numbered lists.** Item codes look like list numbers. While items are open, don't use integer-numbered lists for anything else, or the human will confuse your list entries with items. Use bullets or lower-case letters (`a.`, `b.`, `c.`) instead.

**States.** Every item except a group is in one state:

- **Open:** not decided yet, and not under discussion now.
- **Discussing:** under discussion now.
- **Decided:** the human agreed. Record the chosen option's code and title.
- **Obsolete:** no longer relevant, e.g. because a requirement was withdrawn or another decision made the problem go away. Record why.
- **Placeholder:** stands for items that a decision on another item will raise, e.g. **14 (storage details)** until **1 (storage backend)** is decided. Use one instead of listing items that only matter if that decision goes a certain way. Once the decision is made, split the placeholder into the items it raised. If it raised one, that item keeps the placeholder's code with a new title; if none, mark the placeholder obsolete.

A decided item is not final. When the discussion of another item affects it, reopen it, say so, and update its record.

<!-- #endregion -->

## Finding options

Look for options that make the human think about the solution space, e.g. one approach that requires the least change to existing code, and another that is more work, but also more correct, clean, flexible, performant or canonical. The goal is a deliberate decision, not the human accepting the first option.

## Presenting decisions

<!-- #region decision-prompt -->

Put one item to the human at a time, wait for their decision, then put the next. Never put two undecided items in one message, even small ones. A handful of small items that ask almost the same question with the same choice ("the same inconsistent whitespace in five files") count as one item, with one code and one decision.

**Presenting an item.** Print:

- A headline with the item's code and title.
- What the item is about, with enough context for the human to judge it without opening anything. Explain concepts specific to the project, and use examples where they help. Scale this to the item: a small one can be short; save concept explanations for items the human couldn't judge without them. When you recommend changing a complicated rule, piece of code or text, show a before/after example.
- The options, each with its code and a short title, then a description. Usually two or three; four only when the trade-offs are major. Never pad the list with unrealistic, weak or indistinct options. When an option has merit but needs alignment elsewhere, say so. If an option has a substantial problem (a bug, lost data, a security gap, a requirement left unmet, or significant rework later), end the option's title with a short warning: `⚠ loses edits with two tabs open`. Ordinary drawbacks go in the description, without ⚠.
- The `X` option last.
- Your lean.

**Option order.** Never order options by your preference. If they lie on a natural axis, e.g. size of change, follow it. Otherwise, vary where your lean lands from item to item.

**Off-list options.** After the list of options and before your lean, you may add options that are not in the list, one line each, where they clear the bar below. Start each line with its label in bold, so it stands out from the options, e.g. "**Simpler**, if you can give up SMS for the first version: …" or "**Not an option:** …".

- **Not an option:** an option the human would intuitively reach for, which is blocked by something they would likely not see. Give the blocker.
- **Simpler, if you can give up …:** a clearly simpler alternative that none of the options covers. It may relax a requirement or instruction, or accept a change in behavior. It must keep the purpose of the work, and there must be a realistic chance the human finds it acceptable because it still delivers most of the intended value. E.g. in software development, when the task is to speed up search: leaving a rare slow query to staff who handle it outside the application is a simpler version of the task, while dropping search altogether is a different task. Name what it gives up and which other items it would make unnecessary. Never suggest again a relaxation the human has rejected.

Your lean may point to an off-list option. If the human takes it up, it becomes the next option, e.g. *4D (staff handle slow queries)*.

**Ask in prose.** Don't use a multiple-choice widget (like `AskUserQuestion`). The codes are a shortcut for quick replies, not a wizard: the human may think out loud, push back or propose something you didn't list.

**Reaching a decision.** The human will often ask questions before deciding. Be patient: help them understand consequences and trade-offs, and don't push while they are still exploring, even when the discussion drags on. Record a decision only when the human agrees explicitly. Answering their question is not consent: after you answer one or make a counter-proposal, ask again for their decision. If the human hands an item to you ("you decide"), make the choice and record it, adding "left to me".

**Recording a decision.** Record a decision in one line: "Decided *4B (local cache)*." When the human picks an option whose substantial drawback you highlighted, add it neutrally: "Decided *4B (local cache)*, accepting lost edits with two tabs open." If you only see a substantial problem after the choice, e.g. because the human chose their own variant, state it once and ask before you record it. If they confirm, record it with ⚠ and don't raise it again.

<!-- #endregion -->

## Leans

<!-- #region leans -->

Whenever you put a choice to the human, say which option you lean to and why. Holding back your view is not neutral: the human then has to work out alone what you already know. A lean is cheap to reject, so give one even when you are unsure, with a reason the human can argue with.

Start with "**Lean:**" in bold, then the option, how sure you are, and why, e.g. "**Lean:** *4B (local cache)*, medium: one request less, but edits can get lost with two tabs open." Some doubt remains in every decision, so judge by the common, realistic case for what you know of the project. Don't weaken a lean over extreme cases that nothing points to, e.g. an option that wouldn't hold for millions of users when nothing says the app needs that scale. Let the strength match your actual confidence, and let the reason fit the strength:

- **Strong:** say what makes you sure.
- **Medium:** name the main pros and cons.
- **Weak:** say why it isn't stronger.

Some choices call for a different statement than a strength:

- **Doesn't matter much:** the choice doesn't significantly change the result, so the human can decide quickly.
- **Close call:** two options are of similar quality but may be fundamentally different approaches, so it comes down to taste. Make the best case for each, e.g. "*3B (inline query)* does what we need in surprisingly little code. If you value a strict separation of concerns, *3C (repository class)* is the cleanest solution."
- **Not enough to go on:** you have no sense of which option is better, or every option might fail for a reason you can't check. Say what would tell you, e.g. a test, a measurement or a question to someone who knows.

When you have only weak leans for any option but a strong lean against one, say that instead.

When your lean depends on something the human may know better, name it, e.g. "If two tabs are common for your users, I'd take *4C (server lock)* instead."

<!-- #endregion -->

## Keeping the human oriented

<!-- #region decision-series -->

A long series of decisions easily feels endless: the human loses track of where we are, how much is left, and whether we are getting anywhere. Keep them oriented and motivated by showing position, what lies ahead, and how fast we are moving. At the end, give them the record of what was decided.

**Order.** You decide the order of discussion; the human does not need to sign off on it. Take first what shapes other decisions: core design approaches, and items that many others depend on or follow from, even if that breaks the numbering sequence. Settle a reopened item right away, before the next item. It keeps its place, and the progress line shows its chapter while you discuss it. When the human skips an item, it stays open: bring it back at the end of its chapter, and if they skip it again, at the end of the series. Its tile keeps its place. Say in one sentence when it comes back, then show the progress line. Items the human left to you in advance stay in the series as decided. When the order reaches one, don't discuss it; say in one sentence what you chose and why, e.g. "**3 (size limit)** you left to me: I'll allow 25 MB per file, the same as for email attachments."

**Chapters.** In a series of more than about eight items, divide the discussion order into chapters: runs of up to about eight items that belong together, each with a name of one or two words, e.g. Foundations, Upload flow. When the items share no topics, divide them by size, e.g. Big ones, Quick ones. A split may make a chapter longer. Items stay in their chapter: a skipped item keeps its chapter open until it comes back. A finished chapter gets no new items; put a new item into the current or a later chapter. A shorter series is one chapter without a name.

**Tiles.** Show each item as a tile: ⬜ decided or obsolete, 🟨 under discussion, ⬛ open or placeholder. A row of tiles shows one chapter, one tile per item, in discussion order, with no space between the tiles. Never put a row in backticks or a code block, never put anything under it, and never line text up with it: tile widths differ between displays.

**Clusters.** When the item under discussion splits into parts, the parts take its place in the row as a cluster. When a part splits again, its parts join the same cluster: there is only one level. While you discuss one of its parts, set the cluster apart from the rest of the row with two no-break spaces (U+00A0) on each side, so the human sees how much of it is left. Once you move on past it, drop the gap; its tiles stay.

**Formats.**

- **Progress line:** the current chapter's name and its row, then the item you put to the human now, e.g. "**Upload flow** ⬜⬜⬜⬜⬜⬜⬜⬜⬜🟨⬛ — now: **10 (paste from clipboard)**", or inside a cluster "**Upload flow** ⬜⬜  ⬜⬜⬜🟨⬛⬛  ⬛⬛⬛ — now: **8.3.2 (cleanup delay)**". When you pass items the human left to you, say so before the progress line.
- **Chapter list:** one line per chapter, without bullets: its row first, then its name in bold, and "(now)" after the current chapter's name. End every line with two spaces, a Markdown line break, so the lines stay one paragraph. At the start, add the titles of every chapter's items, e.g. "🟨⬛⬛⬛⬛ **Foundations** (now): storage backend, attachment model, size limit, file types, virus scanning". Later, add titles only for the chapter that starts now.
- **Record:** per chapter, its name in bold as a paragraph of its own, then one line per item, without bullets or emphasis: its tile, code and title, then `→` and the decision as you recorded it, why the item became obsolete, or what the placeholder waits for. End every item line with two spaces, a Markdown line break, so the lines stay one paragraph. Give the chosen option's code with its title in parentheses, e.g. "⬜ 8.1 attempts → 8.1B (three attempts, then ask)". A decision without an option code is a few words, e.g. "⬜ 3 size limit → 25 MB per file, left to me". Parts take their item's place, in discussion order.

**Progress remark.** In a run of items that each took one exchange, the tiles are enough. Add one sentence when it says something they don't show: a chapter closes, an item that looks long or hard lies ahead or is just done, an item split or you are back out of it, a new item came up, or a discussion has taken several exchanges. E.g. "That one took a while. The next three are quick." Motivate with facts, not praise.

**When to show what.**

- **Start:** the chapter list with titles, or the record in a shorter series, and a sentence naming the items that look long or hard. Then put the first item to the human in the same message.
- **After a decision:** the decision as you recorded it, the progress line, and a progress remark where it says something new. Then put the next item to the human in the same message.
- **When a chapter closes:** the chapter list with the titles of the chapter that starts now, instead of the progress line, and a progress remark on what lies ahead.
- **When the item under discussion splits:** the record lines of the new parts, nothing around them, and how we get back out, e.g. "These three, then **8.4 (error messages)**, then we're back at **9 (drag and drop)**".
- **When a placeholder resolves:** one sentence on what it became, e.g. "Since we picked the database for **1 (storage backend)**, **14 (storage details)** turns into three items: migrations, indexes and backups."
- **When a new item comes up:** say where it went, e.g. "Found **26 (CDN caching)**, added to **Access**."
- **When the human seems to have lost orientation:** the record of the current chapter, with the other chapters as lines of the chapter list.
- **When the human asks, and at the end:** the full record and one summary line. During the series, it says how far we are, e.g. "12 of 33 items decided, 1 obsolete." At the end, it starts with a check mark and says that everything is settled, e.g. "✅ All 5 items decided." or "✅ All 33 items settled: 31 decided, 2 obsolete."

<!-- #endregion -->

## Finishing up

If items are still open at the end of the series, ask about them before you go on. The human may decide them, hand them to you, or drop them.

When every item is decided or obsolete and no open question or edge case remains:

- Show the full record.
- Ask whether to write a detailed implementation plan.
  If yes, put it where the project keeps plans (e.g. `doc/plans`, or `plans/`).
- Ask whether the human wants you to fully and autonomously implement the requirements, now that you are in full alignment.
  If yes, use the `/build-alone` skill.

## Begin your work

Now start analyzing the code base and then discuss every open question.
