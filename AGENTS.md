# Working in this repository

A personal collection of Agent Skills. Each skill is a self-contained directory under
`skills/<name>/`, with its own `SKILL.md` and whatever references, scripts and tests it
needs.

## Commits

**Prefix the subject with the skill you worked on**, lowercase after the colon:

    diff-tour: pack chapters into forks rather than one fork each
    self-review: ask the reviewer for a verdict, not a summary

The prefix is what makes `git log --oneline` readable in a repo where unrelated skills
sit side by side — you can see at a glance which skill a change belongs to, and
`git log --oneline | grep '^\w* diff-tour:'` is the history of one skill.

**A change that is not about one skill takes no prefix**: repo-wide housekeeping, the
README, this file.

    Ignore Python bytecode caches

Write the subject as an imperative describing the change, not the file touched. Don't
add a body unless the reason genuinely does not fit in the subject.

## A skill's own conventions win

Anything about how a skill works — its procedure, its file layout, how its tests run —
belongs in that skill's own documentation, and that documentation is the authority. This
file only covers what is true across the repository.

Before editing a skill, read the `MAINTAINING.md` in its folder, if there is one: it holds
the notes for agents that edit that skill.

Be selective with feedback from agents that used a skill: one job is an agent's whole world,
not ours. Adopt only what improves the skill for most jobs, as a general rule said briefly,
and weigh it against the skill's size. Reject what is specific to one agent's task.

Where a skill has tests, run them before committing a change to it. `diff-tour`, for
instance, has `skills/diff-tour/tests/test_difftour.py`.

`bin/test-all.sh` runs everything: the repo-wide suites under `tests/`, then each
skill's own suite. It discovers suites rather than listing them, so a new skill's tests
are picked up with no wiring. GitHub Actions runs that same script
(`.github/workflows/tests.yml`) on every push to main and on every pull request, so
"passes locally" and "passes on CI" are the same command. A branch with no pull request
open gets no CI run, which is the price of never running twice for one push. It needs only `python3`, `git` and `bash` — never add a pip install or a
version manager to either side.

CI deliberately runs a newer Python than this machine, which is the direction that warns
you early instead of flattering you. Keep the Python here compatible with both: standard
library only, no syntax newer than the oldest interpreter in use.

## Frontmatter has to parse for someone else's parser

`bin/check_frontmatter.py` checks every `skills/*/SKILL.md` frontmatter. Run it after
touching any frontmatter.

Claude Code reads frontmatter leniently, so a description that is not valid YAML loads
fine here and fails for whoever installs the skill with a stricter tool. The trap is that
a description is a long paragraph of prose: write `or commit: "walk me through this"` in
an unquoted value and YAML reads the colon-space as a key/value separator. Quote the
value or make it a block scalar (`description: >-`) when the prose needs punctuation that
YAML wants for itself.

## Dependencies or shared text

When several skills need the same behavior, they get it in one of two ways.

**A dependency**, when a reasonable user would want to swap it for their own skill or the
harness's built-in one, and the skill still does its core job without it. `build-alone`
defaults to `/self-review`, but someone may prefer their own reviewer. Every dependency is
one more install for users, and a user may install a skill without it, leaving the agent to
substitute, so a dependency must never carry a skill's core.

**A partial**, when the text is part of how the skill behaves or speaks, so a user who
installed only this skill must get it: how options are presented, how leans are stated,
how progress is shown.

### Partials

Each partial's source is `partials/<name>.md`. Look there before writing prose that a
partial may already cover; a new skill should build on existing partials rather than
redefine them. When something you add to a skill repeats a substantial part of another
skill, propose turning it into a partial.

A skill embeds a partial between markers:

    <!-- #region leans -->
    …
    <!-- #endregion -->

A region can also sit in a Markdown file in the skill's `references/` folder, for shared text the skill needs only in some runs, e.g. the rules for going through decisions, which `trim-code` needs only when the human asks to discuss. The skill then points to that file at the step that needs it.

`bin/sync-partials` rewrites every region from its source. Never edit inside a region: edit
the partial, then run the script. `tests/test_partials.py` fails when a region differs
from its source or names a partial that does not exist. To diverge on purpose, a skill
deletes the markers and owns the text. Ask the human before you remove a region.

The markers say nothing on purpose. An agent that loads an installed skill knows nothing of
this repo. A path or an explanation in a marker sends it looking for files it does not have.

Write partials so they fit into any skill:

- One concept per partial. Split along topics a skill might want to take or replace on its
  own. A concept lives in the partial that uses it, and moves to a more basic partial once
  a second partial needs it.
- No headings: they clash with the headings of the skill around the region. Structure a
  partial with bold lead-ins. A long partial may use `####` headings and no other level
  (the test checks this). Place such a region last in its section, or the text after it
  reads as part of the partial's last sub-section.
- Paragraphs and flat bullets only. Partials never include each other and never name other
  skills; a call to another skill stays in the skill's own prose and its dependency table.
- A partial should not know the details of other partials. Where it builds on something
  another one covers, refer to it in abstract terms, e.g. "decisions with codes and states".
- Nothing specific to one skill or one domain: `slow-down` is used for writing and
  strategy, too. Use the terms the existing partials use; the glossary in
  `partials/decisions.md` defines the terms for going through decisions. Don't bring in
  synonyms for them. The skill's own prose connects them to its world, e.g. "Each question,
  blocker or choice you discovered becomes a decision."
- Examples follow the rules of all partials, e.g. a code always comes with its title.
  Agents copy examples more faithfully than they follow rules.
- No variables or conditionals. Text that differs between skills goes outside the region.

## Move what only one step needs into `references/`

Keep in SKILL.md what the agent needs throughout the run, above all its judgement. Move
text it needs only at one step, or that only some readers need, such as the instructions for
sub-agents, into the skill's `references/` folder. Point to the file at the step that needs
it. Don't tell the agent to read it again after a summary: the harness tells it which files
it read before. `tests/test_reference_files.py` fails when a SKILL.md names a file in
`references/` that does not exist.

## Mode words go into the description, not into argument fields

A skill that takes a mode word, like `trim-code`'s level, names its values in its
`description`. Don't use `argument-hint`, `arguments` or other frontmatter fields outside the
[Agent Skills spec](https://agentskills.io/specification): uploads to claude.ai and the
Skills API reject them with an error.

## Skills that use other skills declare it in a dependency check

A skill whose instructions tell the agent to use another skill from this repo carries a
`## Dependency check` section directly after its title and intro paragraph, before any
other `##` heading. It holds the `dependency-check` partial, then a table; only the table
rows differ between skills:

```markdown
## Dependency check

<!-- #region dependency-check -->
…
<!-- #endregion -->

| Skill | Role in this skill |
| --- | --- |
| `/<name>` | <what the skill does in this skill's process, one line> |
```

The table lists exactly the repo skills the body refers to as `/name` in backticks, one row
each. The table is for the agent running the skill: "you" is that agent and the user is "the
human". The role column says what the dependency does in *this* skill's process, in this
skill's own words, with what helps the agent substitute it well: when it runs, what it is
not used for, and, where the substitute isn't obvious, what it is. Do not paste the other
skill's description; it would drift.

A mention of a skill that is not in this repo, as a contrast or example like
`/code-review`, gets no row. Add its name to `ALLOWLIST` in the test instead.

Call sites in the body stay bare: "use the `/self-review` skill". Do not add a fallback
procedure at the call site, and do not write your own handling of a missing skill anywhere
else. The one-line role in the table is all the agent needs to substitute, and a how-to at
the call site invites it to skip the installed skill.

When you add, remove or rename a reference to another skill, update the table, and the
skill's `README.md`: its install command and its "Recommended companion skills" list (see "The
README describes the dependencies again" below). `tests/test_skill_references.py` fails when
a referenced skill does not exist, or when the table, the body and the README don't name the
same skills.

## Each skill has a README, and three places list it

Every skill under `skills/` has a `README.md` in its folder: a heading that shows its large
plaque, a short overview of what it does, "How to use" (when to call it, what to say, what
you get back), "Install" with the `npx skills add` command, and for a skill with
dependencies, "Recommended companion skills". Keep it short and abstract: it says what the
skill is for, it doesn't retell the skill's steps or rules. Copy an existing README when you
add a skill, with a plain `# /<name>` heading until its plaque exists.

The skill is also listed in two places:

- **This repo's README:** one entry in a skill list: its small plaque linked to its folder,
  with a short description beside it. Skills are grouped by purpose: building software,
  dealing with decision fatigue, and writing agent instructions. Building software
  starts with the human's highlights, `agree-on-everything`, `code-like-me`, `build-alone`,
  `trim-code` and `diff-tour`, and lists the rest in the order they are used.
- **The shared makandra repo's README** (`makandra/skills` on code.makandra.de, cloned as
  `../makandra-skills`): one row in its skills table, owner `@henning.koch`, the name linked
  to the skill's folder on GitHub (`…/tree/main/skills/<name>`). The skill's files stay in
  this repo only. The rows are the maintainer's own, so changes go straight to `main` there.
  The same highlights lead the maintainer's rows.

After you add, remove or rename a skill, or make a major edit to it, check all three and
update what no longer fits: its `README.md`, its entry here, and its row in the shared repo.

**Plaques** show a skill's slash command on a painted illustration, so a new skill needs
art, and a renamed one needs its plaques rendered again. Before you add or rename a skill,
or when the human wants to change a skill's art, read `artwork/README.md`: it has the steps,
and the prompt you write so the human can generate the art. `tests/test_plaques.py` fails
while a skill has no plaques.

**The README describes the dependencies again, for a person deciding whether to install.**
The install command names the skill and every skill in its dependency table, each on a line
of its own, so the whole package is one paste. "Recommended companion skills" lists the same
skills, one line each. "You" is the reader. A line says in plain words what they gain,
without the skill's internal terms, and for a dependency that holds the maintainer's taste,
that they can replace it. It doesn't copy the role from the table: a role doesn't sell the
skill, and a README line doesn't instruct an agent. When you change a role, check whether
its README line still fits. The list ends with the same sentence in every README, saying
what the agent uses without a companion; when the `dependency-check` partial changes that,
update the sentence in every README.

## Tidy up around a major edit

Before a major edit to a skill, a partial or this file, load the `/skill-hygiene` skill, so
its guidelines shape the edit and your advice. After the edit, run its streamlining pass on
the files you changed, with a sub-agent.

## Never commit a corpus from a private repository

Test fixtures are written from the *shapes* that real diffs and tours revealed, never
copied out of them. If you keep patches or generated tours from a private repository
around to study, keep them outside the repository or gitignore the directory, and check
anything derived from them for private content before it is committed.
