# triskweline/skills

A personal collection of [Agent Skills](https://docs.claude.com/en/docs/claude-code/skills) for use with Claude Code and other agent tools.

## Software development lifecycle

A comprehensive set of skills to move software requirements from idea to deployment,
with strong human direction but minimal context switches. Each skill hands off to the
next, and every skill also works on its own.

- 🧭 **[`/explore-solutions`](skills/explore-solutions/README.md)**: Compares genuinely different approaches to a requirement before anything is planned.
- 🥊 **[`/challenge-requirements`](skills/challenge-requirements/README.md)**: Pushes back on requirement details that cost far more in code than they give.
- 🤝 **[`/agree-on-everything`](skills/agree-on-everything/README.md)**: Settles every decision a plan needs, so an agent can carry it out without further questions.
- 🏗️ **[`/build-alone`](skills/build-alone/README.md)**: Carries requirements to a tested, self-reviewed implementation on its own.
- 🗺️ **[`/diff-tour`](skills/diff-tour/README.md)**: Walks you through a change you must review, as a guided tour with a mark on every hunk.

## Utility skills

Smaller skills that do one job well. The lifecycle skills above use them for single steps of
their process.

- ✂️ **[`/trim-code`](skills/trim-code/README.md)**: Makes a working change simpler, above all by getting duplicated concepts back to one truth.
- 🧹 **[`/skill-hygiene`](skills/skill-hygiene/README.md)**: Keeps skills and agent instructions coherent and lean as they grow.
- 🔍 **[`/self-review`](skills/self-review/README.md)**: Has a fresh sub-agent review the agent's work, and folds in what's valid.
- ✅ **[`/pass-all-checks`](skills/pass-all-checks/README.md)**: Runs every test and linter the project has, and fixes the failures.
- 🌿 **[`/work-in-branch`](skills/work-in-branch/README.md)**: Makes sure work lands on a feature branch instead of `main`.
- ⚔️ **[`/pick-battles`](skills/pick-battles/README.md)**: Cuts a long list of open questions down to the few that most need you.
- 🐢 **[`/slow-down`](skills/slow-down/README.md)**: Goes through many open questions one at a time, each with options and a recommendation.
- 😵‍💫 **[`/wat`](skills/wat/README.md)**: Explains the agent's last message again, plainly, when it lost you.
- 🏛️ **[`/small-council`](skills/small-council/README.md)**: Gets two independent sub-agent opinions on a question, and reconciles them.
- 🧑‍💻 **[`/code-like-me`](skills/code-like-me/README.md)**: The maintainer's taste in how code is built, weighed with judgement.

Each skill's page says what it does, how to use it and how to install it. You can install a
skill without the skills it uses. It will then tell you in one line what is missing and what
it does instead: either a skill of yours that fills the same role, or the step done by hand.
If you would rather have the original, add its name to the `--skill` list of the install
command, which takes any number of skill names.

## Development

### Installing all skills for your user (symlink)

If you maintain this repo locally and want every skill change immediately available in **all** your Claude Code sessions, symlink each one into `~/.claude/skills`:

```bash
bin/link-all.sh
```

This syncs `~/.claude/skills/` to mirror this repo: it creates one symlink per `skills/*` folder, and it prunes stale links for skills that were renamed or removed.

To link into a different directory:

```bash
SKILLS_DIR=~/.codex/skills bin/link-all.sh
```


### Adding a new skill

1. Create `skills/<name>/SKILL.md`.
2. Add YAML frontmatter with a `name` (matching the folder name) and a descriptive `description` so agents can discover it:

   ```yaml
   ---
   name: my-skill
   description: What the skill does and when an agent should use it.
   ---
   ```

3. Write the instructions below the frontmatter.
4. Add `skills/<name>/README.md` with a short overview, how to use it and how to install it,
   and a line for the skill in this README.
5. Run `bin/link-all.sh` to link it into `~/.claude/skills`.

## License

[MIT](LICENSE)
