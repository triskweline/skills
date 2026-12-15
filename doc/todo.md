Refactoring and streamlining existing skills
============================================


code-like-me Feedback from agent runs
=====================================

- It mainly pushed one source for the tag characters and deadline words, a "change both" comment at both the Ruby and browser copies, and the at_line_start: name. The rule to mark duplication was easy to under-apply: the reviewer caught a missing back-reference. The skill is long; a short "top 5 for reviews" section would help.


Ideas for new skills (later)
============================

streamline-rails-tests
----------------------

- A skill that acts on an existing test suite, where code-like-me only holds the principles ("Shape code for cheap tests", "Test effort follows risk")
- Keep E2E tests for the happy paths
- Move the code for permutations and edge cases into modules that fast unit tests can reach, and replace the slow E2E tests that covered them
