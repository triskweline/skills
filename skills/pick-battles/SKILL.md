---
name: pick-battles
description: >-
  Cuts a long list of open questions, decisions or findings down to the few that most
  need the user's input, says how the agent will handle the rest, and leaves alone what is
  outside the task the user asked for. Use when the user says "let's pick our battles", "I
  have limited decision time", "what do you really need from me", "too many questions",
  "stay on the task" or "just what I asked for". May also be used unprompted before
  handing the user an unusually long list of open decisions, if the user confirms the cut.
  Not for going through every item one at a time.
---

# Pick battles

You have presented the human with a ton of information and decision items. The human wants to direct and improve the quality of the work through their input, but has limited decision capacity and wants that time to matter as much as possible. They also want the work to stay on the task they gave you, not grow with everything you found along the way.

## Dependency check

<!-- #region dependency-check -->

This skill uses other skills from triskweline/skills, listed in the table below. Your harness may announce only some of the installed skills to you, so check which of them are installed by looking in its standard skill locations. A skill you do not find there is missing.

If all are available, say nothing about it and go on. For each missing skill, say in one line that it is missing and what you use instead: another skill you have that fills the role, guidance from the human's own agent instructions (e.g. a user-level `CLAUDE.md` or `AGENTS.md`), or your own judgement. Then continue. Report each missing skill only once per conversation, even if this or another skill checks for it again. Where this skill's instructions name a missing skill, use your substitute for the rest of this run. Do not ask whether to install or what to substitute, and never install anything yourself.

<!-- #endregion -->

| Skill | Role in this skill |
| --- | --- |
| `/slow-down` | Goes through the items the human kept, one at a time, after the cut is confirmed. |

## Choose what needs the human

If the items already have numbers, keep them. Otherwise number them in sequence before you sort them. All lists below use these numbers.

**Outside the task.** First set aside the items that are not part of what the human asked for, e.g. problems you found while investigating. Each one you take up makes the work bigger to review, adds risk, and takes the human's attention for something they didn't ask about. So leave them alone by default; the rule on dropping items below doesn't apply to them. Handle one yourself only when the task's result would not work without it. Select one for the human only when it can't wait for a task of its own, e.g. a security hole or data being lost. The rule on the human's responsibility below applies to them, too. Treat items outside the task that come up later the same way.

Go through the other items internally and decide where the quality of the work will benefit the most from the human's input. For this, weigh two things for each item.

What is at stake?

- How much does the choice affect other people? E.g. colleagues that need to work with the human's results, users of the code, customers.
- How much does the choice affect source code? E.g. readability, maintainability, API commitments we can not easily break later.
- How much does the choice affect servers and systems? E.g. availability, performance or security.
- How much does the choice affect the human? E.g. their manual work, decision time or review time.

Would the human's input change the outcome?

- You have real doubt, or several answers are reasonable. Some doubt without the human's confirmation is normal; minor doubt doesn't count.
- The human knows something you can't: business context, team history, what a customer wants.
- It is a matter of the human's taste, like naming or published wording.
- It is hard to undo later.
- Other decisions depend on it.

An item earns the human's attention when something is at stake and their input would change the outcome.

To drop an item, you must name a strong reason for dropping it, e.g. a strong intuition for a solid choice, given what you know of this task and comparable ones. Without one, keep it.

Also select an item when the human's responsibility or decency strongly asks for a human decision, such as HR decisions, commitments to third parties, spending money, legal matters, or personal messages to colleagues or customers.

The item selection is done by your well-reasoned judgement, not by a mechanical threshold. The criteria guide your judgement; they are not a scoring formula. When they pull in different directions, weigh them yourself. The two rules above, on dropping items and on the human's responsibility, are not up for weighing. There is no hard limit to how many items are filtered. If a task honestly requires a lot of human decisions for a good result, it's OK to present all of them. If a task honestly doesn't require a human, it's OK to say so, too.

## One question first

Sometimes one question to the human would let you drop several items you would otherwise keep. Then, before you show the cut, ask it and say what the answer gets them, e.g. "One question first: is this tool used only internally? If so, I can handle 3 of the 9 items myself." Ask at most one question, and only when the answer would let you drop at least two items. Having no question is fine, and minor doubt is no reason to ask.

## Show the cut

Show the human only the most relevant items with a short reasoning for why they made the cut. Mark each item outside the task that you show the human or handle anyway "outside your task", with the reason.

Some items are information, not decisions. Show the ones the human must know under the heading "Worth knowing:", one line each. The bar is high: write a morning briefing for a head of state, not a status report. An item belongs there only when not knowing it would lead the human into a wrong decision, a surprise they'd regret, or a problem others will hold them responsible for. Nearly everything you know would change something the human does; that is not enough. These items need no answer and are not discussed further. All other information goes on the next list as "no action needed".

Then list every other item you have not set aside under the heading "I recommend I handle these myself:", one line each, saying how you would handle it.

Last, list the items outside the task that you set aside under the heading "Outside your task, I'll leave these alone:", one line each.

## Confirm and go on

Ask the human to confirm these lists or correct them, e.g. by naming items they want to decide themselves, or items outside the task they want done after all. Wait for their answer, and don't act on any of those items before it. Then go on with the remaining decision items. If you were already going through them with the human when the cut came up, go back to that. Otherwise use the `/slow-down` skill to go through them with the human one at a time.
