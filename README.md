# triskweline/skills

A personal collection of [Agent Skills](https://docs.claude.com/en/docs/claude-code/skills) for use with Claude Code and other agent tools.

## Building software

A comprehensive set of skills to move software requirements from idea to deployment, with
strong human direction but minimal context switches. They're listed in the order you'd use
them: each hands off to the next, and every one also works on its own.

[<img src="artwork/plaques/explore-solutions/index.png" alt="/explore-solutions" height="50">](skills/explore-solutions)<br>
Compares genuinely different approaches to a requirement before anything is planned.

[<img src="artwork/plaques/challenge-requirements/index.png" alt="/challenge-requirements" height="50">](skills/challenge-requirements)<br>
Pushes back on requirement details that cost far more in code than they give.

[<img src="artwork/plaques/agree-on-everything/index.png" alt="/agree-on-everything" height="50">](skills/agree-on-everything)<br>
Settles every decision a plan needs, so an agent can carry it out without further questions.

[<img src="artwork/plaques/build-alone/index.png" alt="/build-alone" height="50">](skills/build-alone)<br>
Carries requirements to a tested, self-reviewed implementation on its own.

[<img src="artwork/plaques/work-in-branch/index.png" alt="/work-in-branch" height="50">](skills/work-in-branch)<br>
Makes sure work lands on a feature branch instead of `main`.

[<img src="artwork/plaques/code-like-me/index.png" alt="/code-like-me" height="50">](skills/code-like-me)<br>
The maintainer's taste in how code is built, weighed with judgement.

[<img src="artwork/plaques/trim-code/index.png" alt="/trim-code" height="50">](skills/trim-code)<br>
Makes a working change simpler, above all by getting duplicated concepts back to one truth.

[<img src="artwork/plaques/pass-all-checks/index.png" alt="/pass-all-checks" height="50">](skills/pass-all-checks)<br>
Runs every test and linter the project has, and fixes the failures.

[<img src="artwork/plaques/self-review/index.png" alt="/self-review" height="50">](skills/self-review)<br>
Has a fresh sub-agent review the agent's work, and folds in what's valid.

[<img src="artwork/plaques/diff-tour/index.png" alt="/diff-tour" height="50">](skills/diff-tour)<br>
Walks you through a change you must review, as a guided tour with a mark on every hunk.

## Talking with the agent

For when a conversation needs a different pace, a plainer explanation or a second opinion.

[<img src="artwork/plaques/slow-down/index.png" alt="/slow-down" height="50">](skills/slow-down)<br>
Goes through many open questions one at a time, each with options and a recommendation.

[<img src="artwork/plaques/pick-battles/index.png" alt="/pick-battles" height="50">](skills/pick-battles)<br>
Cuts a long list of open questions down to the few that most need you.

[<img src="artwork/plaques/wat/index.png" alt="/wat" height="50">](skills/wat)<br>
Explains the agent's last message again, plainly, when it lost you.

[<img src="artwork/plaques/small-council/index.png" alt="/small-council" height="50">](skills/small-council)<br>
Gets two independent sub-agent opinions on a question, and reconciles them.

## Writing agent instructions

For skills, `AGENTS.md` and similar files that steer agents.

[<img src="artwork/plaques/skill-hygiene/index.png" alt="/skill-hygiene" height="50">](skills/skill-hygiene)<br>
Keeps skills and agent instructions coherent and lean as they grow.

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
   and an entry for the skill in this README's list.
5. Give it plaques, as [`artwork/README.md`](artwork/README.md) describes.
6. Run `bin/link-all.sh` to link it into `~/.claude/skills`.

## License

[MIT](LICENSE)
