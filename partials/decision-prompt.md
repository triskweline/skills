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
