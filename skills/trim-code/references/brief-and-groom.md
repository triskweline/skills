# Briefing the passes, grooming their ideas

The main agent reads this file at step 1, and uses it again at step 3.

## Step 1: brief the passes

Use three fresh sub-agents, a concept pass, a structure pass and a local pass, not forks of
your context: they should see the code, not your justifications for it. They are also your
outside view on the outcomes, since they didn't write the code. Run them in parallel. For a
small diff, up to a few hundred changed lines, one fresh sub-agent may take all three
passes. For a large one, split the concept pass by area, so no part of the inventory gets a
shallow look. When your caller limits sub-agents, give each one more passes. Give every pass
the same brief:

- **Requirements:** what you know about them, without your reasoning about how you built the
  diff. Quote the ticket or the human's own words where you can: one paraphrased word can
  steer the findings. Say that a requirement detail which forces a second version of a
  concept is to be reported and questioned, not obeyed silently.
- **Decisions already made:** what the human chose or raised themselves, with their own
  reasons where they gave any, quoted. Decisions left to you, and details of a plan you
  wrote, are your own choices, even when the human approved the plan as a whole. Design
  principles count if the human asked for them, or if they are stated in code or project
  docs that existed before the diff. Your own design choices and reasons don't count, even
  where you wrote them into the code.
- **Questions the human asked** about the structure, quoted.
- **The diff:** a commit range or list of commits, with the paths it is limited to, if any.
  For uncommitted work, run the script's `init` with `--base` and the base branch now (see
  `references/apply.md`), and give the passes the `diff.patch` it writes into the run
  directory: a plain `git diff` leaves out new files nobody added yet.
- **What to read:** the paths of this skill's `SKILL.md` and `references/passes.md`, with
  the instruction to read the intro of `SKILL.md` and its sections "Terms", "Concepts" and
  "Outcomes", then in `passes.md` "Rules for all passes" and the pass's own section. If a
  pass can't read files, paste these sections verbatim instead; never paraphrase them.

## Step 3: groom the ideas and decide their outcomes

Wait for all passes. Then add what you know and the passes can't: every place where you
built something while knowing of an existing version, with the reason you had then. Each is
an idea like any other. Adding them only now keeps the passes' view independent. Add the
seed ideas a calling skill handed you in the same way. Before such an idea gets an outcome,
give it what a pass would have reported (see "Rules for all passes" in
`references/passes.md`), for a duplicate the inputs on which
the versions differ.

Every trade-off should have been judged by two agents: you, and for an idea a pass reported,
that pass. For the ideas only you bring, your own and the seed ideas no pass reported, give
those you would pursue to one fresh sub-agent. Brief it as in step 1, but instead of a
pass's section, give it each idea with what a pass would have reported, and ask for its
proposed outcome. Where it doesn't propose a trim or a trade-off, the idea is a decision.

Combine ideas that the passes found more than once, and ideas that are alternatives to each
other. When alternatives would end in different outcomes, keep both; the report says which
goes further.

Number every idea that is left, bugs included: R1, R2, R3, … An idea keeps its code whatever
happens to it later, so the human can refer to it quickly. A duplicate's ways back get
letters, like options: R9A (drop the detail), R9B (unify), R9C (accept the duplicate). Use
the codes whenever you talk about an idea, for the rest of the conversation.

Move an idea to "not pursued" when it isn't worth it, when it contradicts a decision about
the code structure in your brief, or when it is cleanup outside the scope. Discard it only
when it is plainly wrong. A duplicate always stays visible (see "Duplicates" in `SKILL.md`).

Decide each idea's outcome by "Outcomes" in `SKILL.md` and your level, taking the passes'
proposals as your outside view. You know the conversation and the passes don't, so you
decide. Watch one bias: you may have written this code, and an author tends to keep it. To
keep a duplicate against a pass's proposal to merge it, you need a reason the human could
check: a decision of theirs about the code structure, or code that existed before the diff,
like an obstacle in Y's shape. Your own reasons from building it don't count, and neither
does a requirement detail on its own. Kept that way, the duplicate is a decision. Where you
go against a pass's proposal and it matters for the human, say so in the item, in a few
words.

Then look at the decisions once more: one you lean to apply, where the balance would have
let you, e.g. an error that would be loud, rare and easy to repair, should be a trade-off,
except at level safe.

Order the ideas: duplicates first, then by how much simpler they make the code.
