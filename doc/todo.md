Refactoring and streamlining existing skills
============================================

- code-like-me, after the walk-through review:
  - Scan for rules that are too hard or too specific and would constrain the coding model's intelligence, keeping it from handling friction and new cases we don't foresee now. The skill should give a strong nudge with my tenets and opinions, but there can always be strong, valid reasons for exceptions.
  - Look for rules the model might misunderstand or take too literally, producing odd code while trying to follow a rule to the letter.
  - Look for rules hidden inside other rules with a different topic, and give them their own place.
  - Check that each rule leads with what is preferred, then names what to avoid and any exceptions.
  - Check that code-like-me and trim-code agree where they cover the same topics. Ideally, code written with code-like-me leaves less to trim later.
  - Decide whether the principles are still short and dense enough for a single skill file, or whether to organize them by topic and/or load topics lazily (e.g. "tests" or "Rails").
  - Scan `tmp/house-rules-arne` (copied from `/tmp/skills/skills/arne.hartherz/house-rules-arne`) for rules to bring into code-like-me. Filter first, and only discuss the rules that fit my skill, intent and opinions. I value Arne's coding style a lot, but he's very detail-oriented and tool-focused, while code-like-me takes a more abstract, principled approach.
  - Write agent instructions for working on code-like-me, so the concerns above stay permanent. Agents editing the skill should push back, e.g. when a future human wants to insert an overly specific rule. Candidate concerns:
    - No rules so hard or specific that they constrain the model's judgement; there can always be strong, valid reasons for exceptions.
    - No wording the model would take too literally.
    - No rules hidden inside other rules with a different topic.
    - Each rule leads with what is preferred, then names what to avoid and any exceptions.
    - code-like-me and trim-code agree where they overlap.
    - Suggested: each principle carries its purpose, so the model can handle cases it doesn't name.
    - Suggested: domain specifics (Rails, Ruby, OOP) only as labelled examples; the principles hold for any stack.
    - Suggested: no quotes or names from private or client code, since the repo is public.
    - Suggested: spend words where the human's taste departs from what a strong model does anyway; leave out what it does by default.
    - Suggested: keep the terms apart: "taste" for the human, "judgement" for the agent, "core tenets" and "preferences" for the two levels.
    - Suggested: change principles from trial evidence (e.g. reviews of real merge requests) rather than from paper reviews alone.
- Later: fresh sub-agent review as a possible second partial family
  - self-review, trim-code and skill-hygiene each describe the same practice in their own words: a fresh sub-agent rather than a fork, briefed with requirements rather than conclusions, findings judged and invalid ones dismissed by the main agent
  


Publishing
==========

- Sync this repo into the shared makandra skills repo (`../makandra-skills`, on GitLab). My colleagues post their skills there, and I'm the only one missing. Main work stays here on GitHub, where I want to stay published. Find a simple way to carry this repo's changes over. The shared repo has a different structure to support several authors, and my skills sometimes name the `triskweline/skills` identifier, e.g. in the dependency check.



Ideas for new skills (later)
============================

streamline-rails-tests
----------------------

- A skill that acts on an existing test suite, where code-like-me only holds the principles ("Shape code for cheap tests", "Test effort follows risk")
- Keep E2E tests for the happy paths
- Move the code for permutations and edge cases into modules that fast unit tests can reach, and replace the slow E2E tests that covered them
