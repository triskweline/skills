Refactoring and streamlining existing skills
============================================

- Later: fresh sub-agent review as a possible second partial family
  - self-review, trim-code and skill-hygiene each describe the same practice in their own words: a fresh sub-agent rather than a fork, briefed with requirements rather than conclusions, findings judged and invalid ones dismissed by the main agent
  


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
