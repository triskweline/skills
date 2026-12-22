# <img src="artwork/cover.webp" alt="triskweline/skills" width="400">

A collection of [Agent Skills](https://docs.claude.com/en/docs/claude-code/skills) built around the idea that agents should do most of the work, but humans should make the decisions that matter and understand the code they own. The skills support the entire development lifecycle, with particular attention to software design, conceptual simplicity, and effective use of human attention.

## Screenshots

Where a skill shows you its results, a lot of care went into keeping them short and easy to
scan. Here are three of them; the other skills' output got the same attention.

<table>
  <tr>
    <td><a href="artwork/screenshots/decision-series.png"><img src="artwork/screenshots/decision-series.png" alt="Going through decisions one at a time" height="200"></a></td>
    <td><a href="artwork/screenshots/trim-code-report.png"><img src="artwork/screenshots/trim-code-report.png" alt="A trim-code report" height="200"></a></td>
    <td><a href="artwork/screenshots/diff-tour-page-diffs.png"><img src="artwork/screenshots/diff-tour-page-diffs.png" alt="A diff tour page" height="200"></a></td>
  </tr>
  <tr>
    <td><a href="skills/agree-on-everything"><code>/agree-on-everything</code></a>: one decision at a time</td>
    <td><a href="skills/trim-code"><code>/trim-code</code></a>: what it simplified, and what it left to you</td>
    <td><a href="skills/diff-tour"><code>/diff-tour</code></a>: a change explained as a tour</td>
  </tr>
</table>

## Install or update all

```bash
npx skills add triskweline/skills --global --skill '*'
```

This installs every skill in its latest version, including skills that are new since you
last installed. Later, `npx skills update -g` keeps them current. To install only some
skills, use the install command on a skill's page: it brings along the companion skills
that skill works best with. Drop `--global` to install into the current project instead
of your user account.

## Building software

A comprehensive set of skills to move software requirements from idea to deployment, with
strong human direction but minimal context switches. Each covers one step, and every one
also works on its own. The highlights come first, the rest follow in the order you'd use
them.

[<img src="artwork/plaques/agree-on-everything/index.png" alt="/agree-on-everything" height="35" align="left">](skills/agree-on-everything)
Settles every decision a plan needs, so an agent can carry it out without further questions.<br clear="left">

[<img src="artwork/plaques/code-like-me/index.png" alt="/code-like-me" height="35" align="left">](skills/code-like-me)
The maintainer's taste in how code is built, weighed with judgement.<br clear="left">

[<img src="artwork/plaques/build-alone/index.png" alt="/build-alone" height="35" align="left">](skills/build-alone)
Carries requirements to a tested, self-reviewed implementation on its own.<br clear="left">

[<img src="artwork/plaques/trim-code/index.png" alt="/trim-code" height="35" align="left">](skills/trim-code)
Makes a working change simpler, above all by getting duplicated concepts back to one truth.<br clear="left">

[<img src="artwork/plaques/diff-tour/index.png" alt="/diff-tour" height="35" align="left">](skills/diff-tour)
Walks you through a change you must review, as a guided tour with a mark on every hunk.<br clear="left">

[<img src="artwork/plaques/explore-solutions/index.png" alt="/explore-solutions" height="35" align="left">](skills/explore-solutions)
Compares genuinely different approaches to a requirement before anything is planned.<br clear="left">

[<img src="artwork/plaques/challenge-requirements/index.png" alt="/challenge-requirements" height="35" align="left">](skills/challenge-requirements)
Pushes back on requirement details that cost too much, defeat their own purpose or break a promise.<br clear="left">

[<img src="artwork/plaques/work-in-branch/index.png" alt="/work-in-branch" height="35" align="left">](skills/work-in-branch)
Makes sure work lands on a feature branch instead of `main`.<br clear="left">

[<img src="artwork/plaques/pass-all-checks/index.png" alt="/pass-all-checks" height="35" align="left">](skills/pass-all-checks)
Runs every test and linter the project has, and fixes the failures.<br clear="left">

[<img src="artwork/plaques/self-review/index.png" alt="/self-review" height="35" align="left">](skills/self-review)
Has a fresh sub-agent review the agent's work, and folds in what's valid.<br clear="left">

## Dealing with decision fatigue

Agents send you a steady stream of non-trivial decisions, and after a while your brain checks
out. These skills help you refocus and ration your limited attention.

[<img src="artwork/plaques/slow-down/index.png" alt="/slow-down" height="35" align="left">](skills/slow-down)
Goes through many open questions one at a time, each with options and a recommendation.<br clear="left">

[<img src="artwork/plaques/pick-battles/index.png" alt="/pick-battles" height="35" align="left">](skills/pick-battles)
Cuts a long list of open questions down to the few that most need you.<br clear="left">

[<img src="artwork/plaques/wat/index.png" alt="/wat" height="35" align="left">](skills/wat)
Explains the agent's last message again, plainly, when it lost you.<br clear="left">

[<img src="artwork/plaques/small-council/index.png" alt="/small-council" height="35" align="left">](skills/small-council)
Gets two independent sub-agent opinions on a question, and reconciles them.<br clear="left">

## Writing agent instructions

For skills, `AGENTS.md` and similar files that steer agents.

[<img src="artwork/plaques/skill-hygiene/index.png" alt="/skill-hygiene" height="35" align="left">](skills/skill-hygiene)
Keeps skills and agent instructions coherent and lean as they grow.<br clear="left">

Each skill's page says what it does, how to use it and how to install it. Its install
command brings along its companions, the other skills it works with. Each is optional, and
the page says what each adds.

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
4. Add `skills/<name>/README.md`, and an entry for the skill in this README's list, as
   "Each skill has a README" in [`AGENTS.md`](AGENTS.md) describes.
5. Give it plaques, as [`artwork/README.md`](artwork/README.md) describes.
6. Run `bin/link-all.sh` to link it into `~/.claude/skills`.

## License

[MIT](LICENSE)
