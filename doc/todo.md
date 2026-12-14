Refactoring and streamlining existing skills
============================================

- Once the revised skill set is in good shape overall and we're only polishing details: merge this branch back to `main`
- Later: fresh sub-agent review as a possible second partial family
  - self-review, trim-code and skill-hygiene each describe the same practice in their own words: a fresh sub-agent rather than a fork, briefed with requirements rather than conclusions, findings judged and invalid ones dismissed by the main agent
  


Ideas for new skills (later)
============================

code-like-henning
-----------------

- Not mechanical rules: use judgement, balance, find the sweet spot
- Cohesion, co-location
- Modules should be useful for their callers, even at the cost of a harder implementation. Counter-pattern is anemic models with zero scopes or methods, where all callers make impromptu queries with `where` chains. Some judgement here, e.g. the occasional `where` for adding one more filtering criterium is fine. But not for essentials like "all records for the given user"
- Avoid pseudo-extraction by modules that don't stand on their own
- Give things names
- Tell, don't ask
- Nothing use-case-specific in models
- Trim aggressively, even at the cost of behavior changes
- Or propose to reuse that new code somewhere else

streamline-rails-tests
----------------------

- Have E2E tests for the happy paths
- Move all the code for permutations and edge cases into modules where we can write fast unit tests
