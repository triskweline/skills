---
name: pass-all-checks
description: Confirm a change hasn't broken anything by running every test and linter the project has, by the fastest route, and fixing the failures yourself. The slow, exhaustive check of the whole codebase. Use after a non-trivial change before calling it done, when the user asks to run the tests, the suite or the linters, or to check that nothing is broken, or to find out which checks a project runs.
---

# Pass all checks

Run every test and linter the project has, and fix what fails. A full run is a large
investment: in a non-trivial app, the end-to-end tests (E2E tests, which drive a browser
through the app) easily take 10–20 minutes, even spread over many CPUs. So make it at the
end, after cheaper checks passed.

## Decide the test route first

Decide how the full suite will run before you run anything, and settle what that route needs
while the human is still there. They may leave as soon as you start.

- **Prefer CI** for any suite that takes more than a few minutes. If a pipeline needs a
  pushed branch or a merge request, push and open a draft merge request yourself, e.g. with
  `glab` or `gh`. Check what starts a pipeline: some projects run one on every push, others
  only for merge requests.
- **Run locally** when the suite is small, or when the project has no CI. The project may
  have tooling to run tests in parallel processes, e.g. `rake parallel:spec`. A parallel run
  exhausts this machine: don't do other expensive work meanwhile, or leave some CPUs free.
- **Permissions:** where your harness or instructions require permission to push or to open
  a merge request, ask for it now, in one question, with the exact title and description of
  the merge request. Don't ask again for what was already granted, e.g. by a skill that
  prepared an autonomous run. If you are a sub-agent, send the request to your main agent,
  so it can ask the human. If a permission is still missing later and nobody answers, run
  the suite locally instead of waiting.

## Find every check

Agents rarely miss the test runner, but often forget the smaller tools: a style linter, a
security scanner, a dependency audit, an autoload check. The CI config defines what must
pass (`.github/workflows/`, `.gitlab-ci.yml`, or `config/ci.rb` in Rails 8.1 and later): if
CI runs it, so do you. Where the project documents for agents how to run its checks, e.g. in
`AGENTS.md` or `CLAUDE.md`, run them that way. Without either, derive the list from the test
directories and the dependency manifest. In a Ruby on Rails app, read
`references/rails-tools.md`: it lists the tools that commonly appear there.

## Verify cheaply first

Don't wait for a full run only to learn that you made a small mistake or broke the
formatting. Before the full suite:

- Run a handful of tests likely related to your edits, e.g. the unit test for the file you
  changed and the E2E test for the screen you worked on.
- Run the linters and fix what they report. Some fix it themselves, e.g. `rubocop -A`.
- Only then start the full suite, by the route you decided.

In a series of small changes, verify each with its own related tests, and run the full suite
once at the end, not after each change.

## Handle failures yourself

Fix failures without the human; stop only for a true blocker, e.g. the E2E tests don't start
at all and you can't tell why. Address all failures of a run, verify the fixes by running
the failed tests locally, and only then invest in another full run.