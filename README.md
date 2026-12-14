# triskweline/skills

A personal collection of [Agent Skills](https://docs.claude.com/en/docs/claude-code/skills) for use with Claude Code and other agent tools.

## Software development lifecycle

A comprehensive set of skills to move software requirements from idea to deployment,
with strong human direction but minimal context switches. Each skill hands off to the
next, and every skill also works on its own.

### 🧭 [`/explore-solutions`](skills/explore-solutions/SKILL.md)

> Explores the solution space for a requirement before planning: scans the codebase, generates
> genuinely different approaches, compares their trade-offs from a bird's-eye view, and narrows
> down to a primary candidate and its fallbacks. Ends with candidates, not a plan.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill explore-solutions
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

### 🥊 [`/challenge-requirements`](skills/challenge-requirements/SKILL.md)

> Pushes back on the few requirement details that cost far more in code than they give the
> customer, before anything is built: details that force a second version of something the
> application already has, a new mechanism or a change to an existing feature, often because
> they are a wrong memory of how the application works. Puts each to you with what it costs
> and what giving it up would unlock, and writes the questions for the customer.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill challenge-requirements
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

### 🤝 [`/agree-on-everything`](skills/agree-on-everything/SKILL.md)

> Turns a requirement with a settled approach into a plan an agent can execute without further
> questions. Walks through the future implementation, surfaces every decision, edge case and
> blocker, and settles each one with you before any code is written.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill agree-on-everything \
>   challenge-requirements \
>   pick-battles
> ```
>
> The first name is the skill itself, the rest are the skills it uses for single steps of its
> process. They are optional: leave any of them out and the agent tells you in one line what
> is missing and what it does instead. Drop `--global` to install into the current project instead
> of your user account.

</details>

### 🏗️ [`/build-alone`](skills/build-alone/SKILL.md)

> Carries a set of requirements all the way to a tested, self-reviewed implementation that is
> ready to hand back. Confirms requirements, branches, tests, trims, verifies and self-reviews
> on its own, interrupting you only for true showstoppers.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill build-alone \
>   agree-on-everything \
>   challenge-requirements \
>   work-in-branch \
>   code-like-me \
>   trim-code \
>   pass-all-checks \
>   self-review
> ```
>
> The first name is the skill itself, the rest are the skills it uses for single steps of its
> process. They are optional: leave any of them out and the agent tells you in one line what
> is missing and what it does instead. `code-like-me` holds the maintainer's opinionated taste in
> code design; you may replace it with your own. Drop `--global` to install into the
> current project instead of your user account.

</details>

### 🗺️ [`/diff-tour`](skills/diff-tour/SKILL.md)

> Walks you through a diff you did not write but must review and take responsibility for.
> Produces one self-contained HTML report that narrates the change as a tour: chapters in a
> reading order that builds understanding, every hunk beside prose that says what it is for,
> and a mark on each hunk saying how carefully it deserves to be read.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill diff-tour
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

## Utility skills

Smaller skills that do one job well. The lifecycle skills above use them for single steps of
their process.

You can install a skill without the skills it uses. It will then tell you in one line what
is missing and what it does instead: either a skill of yours that fills the same role, or
the step done by hand. If you would rather have the original, add its name to the `--skill` list
of the install command, which takes any number of skill names.

### ✂️ [`/trim-code`](skills/trim-code/SKILL.md)

> Makes a working change simpler, with fewer concepts for a reader to understand. Above
> all, it finds what the change builds a second time next to existing code, and gets back
> to one source of truth. Three sub-agents look for duplicated concepts, missing structure
> and local waste. Applies what keeps the behavior, and also what you would most likely
> want where behavior changes, showing those for review with a clean way to undo each.
> Brings the rest to you as a short list of decisions. Say `safe` to keep all behavior, or
> `aggressive` to also settle decisions on reasoned assumptions.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill trim-code
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

### 🧹 [`/skill-hygiene`](skills/skill-hygiene/SKILL.md)

> Keeps skills and `AGENTS.md` files coherent and lean as they grow through many edits.
> Guides agents while they edit instructions, so ideas stay in one place, rules state their
> purpose, terms stay consistent and nothing contradicts itself. Its streamlining pass has a
> fresh sub-agent look at whole files after larger edits, applies what leaves the agents'
> behavior intact, and brings you only the decisions that would change it.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill skill-hygiene
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

### 🔍 [`/self-review`](skills/self-review/SKILL.md)

> Has a sub-agent review your changes against the requirements for correctness, simplicity,
> regressions and missing tests, then reconciles the feedback and applies what is valid.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill self-review \
>   code-like-me
> ```
>
> The first name is the skill itself; `code-like-me` holds the maintainer's opinionated taste in
> code design, which the review judges by. It is optional: leave it out, or replace it with your
> own. Drop `--global` to install into the current project instead of your user account.

</details>

### ✅ [`/pass-all-checks`](skills/pass-all-checks/SKILL.md)

> Enumerates every check the project runs, from its CI config and docs, so that no linter is
> forgotten. Then runs the entire test suite by the fastest route (local, parallel, or CI) and
> fixes every failure. The slow, exhaustive check across current and past features.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill pass-all-checks
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

### 🌿 [`/work-in-branch`](skills/work-in-branch/SKILL.md)

> Makes sure work happens on a properly named feature branch, following the repo's naming
> convention, instead of landing unreviewed on a protected branch like `main`.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill work-in-branch
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

### ⚔️ [`/pick-battles`](skills/pick-battles/SKILL.md)

> Cuts a long list of open questions and decisions down to the few where your input improves
> the work the most. Lists everything else in one line each with how the agent would handle it
> on its own, and leaves alone what is outside the task you asked for. Waits for you to confirm
> these lists, then goes through your items one at a time.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill pick-battles \
>   slow-down
> ```
>
> The first name is the skill itself, the rest are the skills it uses for single steps of its
> process. They are optional: leave any of them out and the agent tells you in one line what
> is missing and what it does instead. Drop `--global` to install into the current project instead
> of your user account.

</details>

### 🐢 [`/slow-down`](skills/slow-down/SKILL.md)

> Slows down a conversation where the agent raised more open questions or findings than you
> can take in at once. Goes through them one at a time, each explained in plain language
> with plenty of context, a few clear options and a recommendation, and waits for your choice
> before moving on.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill slow-down \
>   pick-battles
> ```
>
> The first name is the skill itself, the rest are the skills it uses for single steps of its
> process. They are optional: leave any of them out and the agent tells you in one line what
> is missing and what it does instead. Drop `--global` to install into the current project instead
> of your user account.

</details>

### 😵‍💫 [`/wat`](skills/wat/SKILL.md)

> When the agent's message lost you, type `/wat`. It explains its point again in plain
> language, with the context you were missing, and keeps every fact, name and condition. It
> stays plain until the topic changes.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill wat
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

### 🏛️ [`/small-council`](skills/small-council/SKILL.md)

> Before you settle a question, type `/small-council`. The agent asks two fresh sub-agents,
> on two different models where it can, for their independent opinions, checks what they
> claim, and tells you where they agree, where they differ and what it thinks now.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill small-council
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

### 🧑‍💻 [`/code-like-me`](skills/code-like-me/SKILL.md)

> The maintainer's principles for designing code: how modules serve their callers, where code
> lives, when to share or keep apart, how code fails, how it's named and tested. The agent
> weighs them with judgement before it designs a change, and uses them when it reviews code.
> These are the maintainer's opinions, mostly mainstream with a few strong stances. Installing
> it means adopting them; otherwise replace it with your own version, or leave it out.

<details>
<summary>Install this skill</summary>

> ```bash
> npx skills add triskweline/skills --global --skill code-like-me
> ```
>
> Drop `--global` to install into the current project instead of your user account.

</details>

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
4. Run `bin/link-all.sh` to link it into `~/.claude/skills`.

## License

[MIT](LICENSE)
