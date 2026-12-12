Refactoring and streamlining existing skills
============================================

- trim-code
  - Too much focus on lines of code
  - We should focus on reducing concepts, terms or states, e.g. similar logic to get similar data
  - This is not consistent in the skill
  - Remove safety checks that don't carry their weight, e.g. a function checking the type of every argument, or fallback logic that can never fire in practice (just throw an error instead)
  - Check if we want to adopt anything from https://github.com/foobear/skills/commit/f2559c819333e095e186669a5d5ab6ea6931ca2a
  - Check if we want another independent judge of the trade-offs (changes applied although they change behavior), or at least offer one for borderline items
- Later: fresh sub-agent review as a possible second partial family
  - self-review, trim-code and skill-hygiene each describe the same practice in their own words: a fresh sub-agent rather than a fork, briefed with requirements rather than conclusions, findings judged and invalid ones dismissed by the main agent
- decision-series: Check if we need guidance for starting a series while we're already in a series. E.g. merge new decisions into current series, or using different color schemes to show progress in parallel series
- decision-series: Agents talk about "chapters" and "series" ("There are no chapters, since the series is short"). The human doesn't know these terms; to them they are just deciding items. Also don't narrate choices about what to show or skip. Keep that internal and just do it.
- decision-series: Instead of a separate sentence naming the items that look long or hard, mark them in the list itself, e.g. "⬛ 2 two kinds of unify — *looks hard*" in the record, or "attachment model *(hard)*" in a chapter list with titles.
- Partials as shared reference files for all skills (postponed): every copy of a partial as a reference file, loaded once per conversation via an identity in the pointer. Reviews and a trial design are in tmp/partials-as-references/. Key facts: the docs say Claude Code reattaches the first 5,000 tokens of each used skill after a summary, but a test with a manual `/compact` (Claude Code 2.1.346) showed no skill text reattached at all, only the summary; auto-compaction is untested. Skipping a read by identity fails silently after a summary. Side steps (challenge-requirements, trim-code's discuss) already load their decision text lazily.
- pick-battles: I used the skill for the wrong purpose intuitively. This is on me, but let's talk about whether this needs to be handled by the skill, or needs a new skill. Basically I asked the agent to handle an issue, and during investigation it brought back 5 more minor findings and immediately wanted to fix them, too. I did not want to decide, review or risk code changes for anything than the issue I asked it about, so I wrote `/pick-battles` under the (wrong) asssumption it would get the agent focused back on our main task. But pick-battles does not work like that: It only reduces MY decisions, and the agent will still process all the other minor tasks autonomously.
  


Ideas for new skills (later)
============================

small-council
-------------

- Ask a pair of sub-agents to weigh in on the current task or item. If available, use two different models (e.g. Opus + Fable for Anthropic).
- Reconcile the two sub-agents' opinions with your own, then present the result to the human.

code-like-henning
-----------------

- Not mechanical rules: use judgement, balance, find the sweet spot
- Cohesion, co-location
- Modules should be useful for their callers, even at the cost of a harder implementation
- Give things names
- Tell, don't ask
- Nothing use-case-specific in models
- Trim aggressively, even at the cost of behavior changes
- Or propose to reuse that new code somewhere else

streamline-rails-tests
----------------------

- Have E2E tests for the happy paths
- Move all the code for permutations and edge cases into modules where we can write fast unit tests
