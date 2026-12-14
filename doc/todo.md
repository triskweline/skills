Refactoring and streamlining existing skills
============================================

- Later: fresh sub-agent review as a possible second partial family
  - self-review, trim-code and skill-hygiene each describe the same practice in their own words: a fresh sub-agent rather than a fork, briefed with requirements rather than conclusions, findings judged and invalid ones dismissed by the main agent
  


Ideas for new skills (later)
============================

streamline-rails-tests
----------------------

- A skill that acts on an existing test suite, where code-like-me only holds the principles ("Shape code for cheap tests", "Test effort follows risk")
- Keep E2E tests for the happy paths
- Move the code for permutations and edge cases into modules that fast unit tests can reach, and replace the slow E2E tests that covered them
