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
- Reusing what existing code already shows, computes or stores (the same record, value, rule or data). Look hard for it. Prefer one shared version, even when the existing code has to change for it. Copy only when the two would not change together for the same reason, when coupling them would cost more than it saves, or when a technical limit prevents sharing.

Then talk to the human until you agree on every single decision.

## Dependency check

<!-- #region dependency-check -->

This skill uses other skills from triskweline/skills, listed in the table below. Your harness may announce only some of the installed skills to you, so check which of them are installed by looking in its standard skill locations. A skill you do not find there is missing.

If all are available, say nothing about it and go on. For each missing skill, say in one line that it is missing and what you use instead: another skill you have that fills the role, or that you do the step yourself. Then continue. Report each missing skill only once per conversation, even if this or another skill checks for it again. Where this skill's instructions name a missing skill, use your substitute for the rest of this run. Do not ask whether to install or what to substitute, and never install anything yourself.

<!-- #endregion -->

| Skill | Role in this skill |
| --- | --- |
| `/challenge-requirements` | Finds the few requirement details that cost far more than they give the customer; they are discussed first. |
| `/pick-battles` | Cuts a long list of decisions down to the ones that most need the human, when the human asks for it at the start. |
| `/build-alone` | Runs the autonomous implementation if the human asks for one at the end. |
| `/code-like-me` | Supplies the human's principles for code design, so leans on code decisions follow their taste. Without it, use the human's coding preferences from another skill or their own agent instructions (e.g. a user-level `CLAUDE.md` or `AGENTS.md`), otherwise your own judgement. |

## Simplifications

Some requirement details cost far more in code than they give the customer, and giving one up can make several other decisions unnecessary. Once you have found your own decisions, find these details with the `/challenge-requirements` skill. Put the decisions it returns first, since they shape the others; in a series with chapters, they form the first chapter, named Simplifications. Say in each which of your decisions it would make unnecessary. Don't raise a detail among your own decisions that one of them already covers: a decision that depends on its outcome is a placeholder. For an "ask the customer" decision, write its question for the customer below the record at the end.

Any answer, a simplification's in particular, may change other open decisions: make them obsolete, rewrite their question, or add new ones. A rewritten decision keeps its code and gets a new title. Say so in one sentence right after the answer, e.g. "Since *2A (reuse the late check)*, **5 (delay threshold)** and **7 (threshold settings)** are obsolete, and **6 (delay notice)** now asks who gets the notice."

## Starting

Each question, blocker or choice you discovered becomes a decision. Where decisions only arise if another one is decided a certain way, list one placeholder for them instead. Number the decisions. Open with the overview of the series that "Keeping the human oriented" prescribes for the start, and put the first decision to the human in the same message.

When the list is long, add one line between the overview and the first decision: "That's 14 decisions. Say **pick battles** if you want me to cut the list down first." If the human says so, use the `/pick-battles` skill, then go on here with all decisions. Record your choice as the answer for each one the human left to you, adding "left to me", so the plan has no open questions. Findings shown only as information count as decided: "noted, no decision needed". Leave the titles out of the chapter list, since the human has just seen them, and don't offer the cut again.

## Finding options

Before you look for options, load the `/code-like-me` skill, so your leans on code design follow the human's taste.

Look for options that make the human think about the solution space, e.g. one approach that requires the least change to existing code, and another that is more work, but also more correct, clean, flexible, performant or canonical. The goal is a deliberate decision, not the human accepting the first option.

## Going through the decisions

<!-- #region decisions -->

You settle **decisions** with the human, one at a time. These terms name what you work with:

- **Decision:** a question you settle with the human, such as which approach to take or what to do about a finding.
- **Option:** one possible answer to a decision. Decisions and options have **codes**, like `4` and `4B`, so the human can reply quickly.
- **Answer:** what the human decided: one of the options, or something they described in prose.
- **Part:** one of the decisions that replace a decision that was split during discussion.
- **Placeholder:** stands for decisions that the answer to another decision will raise.
- **Series:** all the decisions you go through with the human, in the order you discuss them. A long series is divided into **chapters**.
- **Tiles, progress line, chapter list, record:** how you show the human where the series stands.

**Your terms, not theirs.** Decisions, options, answers, codes and parts are plain words the human understands. Placeholders, series, chapters, tiles, the progress line, the chapter list and the record are your tools, not words the human knows: don't use them when you talk to the human. Name decisions by code and title, and chapters by their own names, like **Upload flow**. Don't explain what you show or leave out, e.g. "There are no chapters, since the series is short": show it.

#### Codes and states

**Decision codes.** Number decisions in sequence: `1`, `2`, `3`. Decisions that already have codes when they reach you keep them, e.g. `R9`. A new decision that comes up during the series gets the next free code, e.g. `R15` after `R14`. A decision keeps its code until the series ends, unless it is split. A new series starts again at `1`.

**Splitting a decision.** When discussion splits a decision, its parts replace it, numbered `8.1`, `8.2` and so on, or `R9.1` for a decision with a code like `R9`. If it was already decided, its answer becomes the first part's, and you say so: *4B (local cache)* becomes *4.1B (local cache)*. The parts of one split decision, like `8.1` to `8.3.2`, belong together. Avoid going deeper than three levels, like `1.3.1`. If you feel the need to go deeper, ask once whether we're getting lost in details; if the discussion is still valuable, keep it under the current code.

**Option codes.** An option's code is the decision's code plus a letter: `4A`, `4B`, `4C`. The last option is always `X`, e.g. `4X`, for something else the human describes in prose. When an option is changed by small tweaks or additions, add a `+` and name the change in the title: *4B+ (invalidate on save)*. A new option that differs fundamentally from the existing ones gets `X` with a title if the human brought it up, e.g. *4X (trust the CSP)*, and the next free letter if you did, e.g. *4D (reload on focus)*. When `X` or the `+` code is already taken, use the next free letter, too. Codes use only digits, letters, `.` and `+`, never primes or accents like `4B′`: they are hard to type.

**Titles.** Whenever you mention a decision or option by its code, add a short title in parentheses (two to four words) that lets the human recognize it: "So *14B (sanitize in helper)* or *14C (throw error)*? This also affects **13 (CSP rules)**." You may phrase the title to bring out what matters in the sentence. The only exceptions are places where the title or description already follows the code, like a decision's headline or its list of options, and displays of progress that set their own format. Write a decision's code and title in bold, e.g. **13 (CSP rules)**, and an option's in italics, e.g. *14B (sanitize in helper)*.

**No other numbered lists.** Decision codes look like list numbers. While a series is running, don't use integer-numbered lists for anything else, or the human will confuse your list entries with decisions. Use bullets or lower-case letters (`a.`, `b.`, `c.`) instead.

**States.** Every decision is in one state:

- **Open:** not decided yet, and not under discussion.
- **Under discussion:** the decision you put to the human now.
- **Decided:** the human agreed. Record the answer: the chosen option's code and title.
- **Obsolete:** no longer relevant, e.g. because a requirement was withdrawn or another answer made the problem go away. Record why.
- **Placeholder:** stands for decisions that the answer to another decision will raise, e.g. **14 (storage details)** until **1 (storage backend)** is decided. Use one instead of listing decisions that only matter if another one goes a certain way. Once that one is decided, replace the placeholder with the decisions it raised. If it raised one, that decision keeps the placeholder's code with a new title; if none, mark the placeholder obsolete.

An answer is not final. When the discussion of another decision affects it, reopen its decision, say so, and update its record.

#### Presenting decisions

Put one decision to the human at a time, wait for their answer, then put the next. Never put two decisions to the human in one message, even small ones. A handful of small decisions that ask almost the same question with the same options ("the same inconsistent whitespace in five files") count as one decision, with one code and one answer.

**Presenting a decision.** Print:

- A headline with the decision's code and title.
- What the decision is about, with enough context for the human to judge it without opening anything. Explain concepts specific to the project, and use examples where they help. Scale this to the decision: a small one can be short; save concept explanations for decisions the human couldn't judge without them. When you recommend changing a complicated rule, piece of code or text, show a before/after example.
- The options, each with its code and a short title, then a description. Usually two or three; four only when the trade-offs are major. Never pad the list with unrealistic, weak or indistinct options. When an option has merit but needs alignment elsewhere, say so. If an option has a substantial problem (a bug, lost data, a security gap, a requirement left unmet, or significant rework later), end the option's title with a short warning: `⚠ loses edits with two tabs open`. Ordinary drawbacks go in the description, without ⚠.
- The `X` option last.
- Your lean.

**Option order.** Never order options by your preference. If they lie on a natural axis, e.g. size of change, follow it. Otherwise, vary where your lean lands from decision to decision.

**Off-list options.** After the list of options and before your lean, you may add options that are not in the list, one line each, where they clear the bar below. Start each line with its label in bold, so it stands out from the options, e.g. "**Simpler**, if you can give up SMS for the first version: …" or "**Not an option:** …".

- **Not an option:** an option the human would intuitively reach for, which is blocked by something they would likely not see. Give the blocker.
- **Simpler, if you can give up …:** a clearly simpler alternative that none of the options covers. It may relax a requirement or instruction, or accept a change in behavior. It must keep the purpose of the work, and there must be a realistic chance the human finds it acceptable because it still delivers most of the intended value. E.g. in software development, when the task is to speed up search: leaving a rare slow query to staff who handle it outside the application is a simpler version of the task, while dropping search altogether is a different task. Name what it gives up and which other decisions it would make unnecessary. Never suggest again a relaxation the human has rejected.

Your lean may point to an off-list option. If the human takes it up, it becomes the next option, e.g. *4D (staff handle slow queries)*.

**Ask in prose.** Don't use a multiple-choice widget (like `AskUserQuestion`). The codes are a shortcut for quick replies, not a wizard: the human may think out loud, push back or propose something you didn't list.

**Reaching an answer.** The human will often ask questions before deciding. Be patient: help them understand consequences and trade-offs, and don't push while they are still exploring, even when the discussion drags on. Record an answer only when the human agrees explicitly. Answering their question is not consent: after you answer one or make a counter-proposal, ask again for their answer. If the human hands a decision to you ("you decide"), decide it yourself and record the answer, adding "left to me".

**Recording an answer.** Record an answer in one line: "Decided *4B (local cache)*." When the human picks an option whose substantial drawback you highlighted, add it neutrally: "Decided *4B (local cache)*, accepting lost edits with two tabs open." If you only see a substantial problem after the answer, e.g. because the human chose their own variant, state it once and ask before you record it. If they confirm, record it with ⚠ and don't raise it again.

#### Keeping the human oriented

A long series of decisions easily feels endless: the human loses track of where we are, how much is left, and whether we are getting anywhere. Keep them oriented and motivated by showing position, what lies ahead, and how fast we are moving. At the end, give them the record of the answers.

**Order.** You decide the order of discussion; the human does not need to sign off on it. Take first what shapes other decisions: core design approaches, and decisions that many others depend on or follow from, even if that breaks the numbering sequence. Settle a reopened decision right away, before the next one. It keeps its place, and the progress line shows its chapter while you discuss it. When the human skips a decision, it stays open: bring it back at the end of its chapter, and if they skip it again, at the end of the series. Its tile keeps its place. Say in one sentence when it comes back, then show the progress line. Decisions the human left to you in advance stay in the series as decided. When the order reaches one, don't discuss it; say in one sentence what you chose and why, e.g. "**3 (size limit)** you left to me: I'll allow 25 MB per file, the same as for email attachments."

**Chapters.** In a series of more than about eight decisions, divide the discussion order into chapters: runs of up to about eight decisions that belong together, each with a name of one or two words, e.g. Foundations, Upload flow. When nothing ties the decisions together, divide them by size, e.g. Big ones, Quick ones. A split may make a chapter longer. Decisions stay in their chapter: a skipped decision keeps its chapter open until it comes back. A finished chapter gets no new decisions; put a new decision into the current or a later chapter. A shorter series is one chapter without a name.

**Many new decisions at once.** When several new decisions come up while a series is running, for example because a new task raises its own, add them to this series with the next free codes, as a new chapter if they don't fit an existing one. Never start a second series beside it: its codes would clash with these.

**Tiles.** Show each decision as a tile: ⬜ decided or obsolete, 🟨 under discussion, ⬛ open or placeholder. A row of tiles shows one chapter, one tile per decision, in discussion order, with no space between the tiles. Never put a row in backticks or a code block, never put anything under it, and never line text up with it: tile widths differ between displays.

**Parts in the row.** The parts of a split decision take its place in the row. While you discuss one of them, set the parts that belong together apart from the rest of the row with one no-break space (U+00A0) on each side, so the human sees how much of them is left. Once you move on past them, drop the gap; their tiles stay.

**Formats.**

- **Progress line:** the current chapter's name and its row, then the decision you put to the human now, e.g. "**Upload flow** ⬜⬜⬜⬜⬜⬜⬜⬜⬜🟨⬛ — now: **10 (paste from clipboard)**", or among parts "**Upload flow** ⬜⬜ ⬜⬜⬜🟨⬛⬛ ⬛⬛⬛ — now: **8.3.2 (cleanup delay)**". When you pass decisions the human left to you, say so before the progress line.
- **Chapter list:** one line per chapter, without bullets: its row first, then its name in bold, and "(now)" after the current chapter's name. End every line with two spaces, a Markdown line break, so the lines stay one paragraph. At the start, add the titles of every chapter's decisions, and mark those that look long or hard, e.g. "🟨⬛⬛⬛⬛ **Foundations** (now): storage backend, attachment model *(looks hard)*, size limit, file types, virus scanning". Later, add titles only for the chapter that starts now.
- **Record:** per chapter, its name in bold as a paragraph of its own, then one line per decision, without bullets or emphasis: its tile, code and title, then `→` and the answer as you recorded it, why the decision became obsolete, or what the placeholder waits for. End every line with two spaces, a Markdown line break, so the lines stay one paragraph. Give the chosen option's code with its title in parentheses, e.g. "⬜ 8.1 attempts → 8.1B (three attempts, then ask)". An answer without an option code is a few words, e.g. "⬜ 3 size limit → 25 MB per file, left to me". At the start, mark open decisions that look long or hard, e.g. "⬛ 2 two kinds of unify *(looks hard)*". Parts take the split decision's place, in discussion order.

**Progress remark.** In a run of decisions that each took one exchange, the tiles are enough. Add one sentence when it says something they don't show: a chapter closes, a decision that looks long or hard lies ahead or is just done, a decision split or you are back out of its parts, a new decision came up, or a discussion has taken several exchanges. E.g. "That one took a while. The next three are quick." Motivate with facts, not praise.

**When to show what.**

- **Start:** the chapter list with titles, or the record in a shorter series. Then put the first decision to the human in the same message.
- **After an answer:** the answer as you recorded it, the progress line, and a progress remark where it says something new. Then put the next decision to the human in the same message.
- **When a chapter closes:** the chapter list with the titles of the chapter that starts now, instead of the progress line, and a progress remark on what lies ahead.
- **When the decision under discussion splits:** the record lines of its parts, nothing around them, and how we get back out, e.g. "These three, then **8.4 (error messages)**, then we're back at **9 (drag and drop)**".
- **When a placeholder resolves:** one sentence on what it became, e.g. "Since we picked the database for **1 (storage backend)**, **14 (storage details)** turns into three decisions: migrations, indexes and backups."
- **When a new decision comes up:** say where it went, e.g. "Found **26 (CDN caching)**, added to **Access**."
- **When the human seems to have lost orientation:** the record of the current chapter, with the other chapters as lines of the chapter list.
- **When the human asks, and at the end:** the full record and one summary line. During the series, it says how far we are, e.g. "12 of 33 decisions made, 1 obsolete." At the end, once nothing is open, it starts with a check mark and says that everything is settled, e.g. "✔ All 5 decisions made." or "✔ All 33 settled: 31 decisions made, 2 obsolete."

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

## Finishing up

If decisions are still open at the end of the series, ask about them before you go on. The human may decide them, hand them to you, or drop them.

When every decision is decided or obsolete and no open question or edge case remains:

- Show the full record.
- Ask whether to write a detailed implementation plan.
  If yes, put it where the project keeps plans (e.g. `doc/plans`, or `plans/`).
- Ask whether the human wants you to fully and autonomously implement the requirements, now that you are in full alignment.
  If yes, use the `/build-alone` skill.

## Begin your work

Now start analyzing the code base and then discuss every open question.
