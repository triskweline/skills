---
name: skill-hygiene
description: >-
  Keeps skills, AGENTS.md, CLAUDE.md and similar instruction files for agents coherent and
  lean as they grow through many edits. Use before a non-trivial change to such a file or
  when writing a new one, so its guidelines shape the change, and when asked to streamline,
  tidy up, clean up, trim or dedupe one, typically after a larger edit. Not a general guide to designing skills, not for
  one-off prompts, and not for code or documentation written for humans.
---

# Skill hygiene

Instructions for agents grow one incident at a time. Each fix lands where its author was
working, so ideas get repeated and drift apart, rules turn into chains of exceptions, terms
multiply, and the file costs more context while steering the agent less. These guidelines
keep instructions an agent can follow with judgement: fewer rules, each group with its
purpose, named consistently, and without contradictions.

**Instructions** here are files that steer agents again and again: skills with their
reference files and the sub-agent prompts they keep, `AGENTS.md`, `CLAUDE.md` and similar
files. A **rule** is a single statement in them.

Use the guidelines while you plan, discuss and make an edit to instructions: they help you
avoid mistakes from the start, and advise the human well before anything changes. The
[streamlining pass](#streamlining-pass) at the end looks at whole files, and only runs when
the human asks for it.

The guidelines inform your judgement; they don't overrule the human. When the human asks for
a change that goes against them, make it. Speak up only when it would seriously hurt the
instructions (a contradiction, a widened permission, a rule that will mislead agents), say in
a line what it costs, and then do what the human decides.

## Keep it in proportion

These guidelines serve the edit at hand, not a rewrite. Before you add a rule, look for where
the instructions already cover the idea, or a rule the new one should replace, and change
that instead of adding beside it. When you change a rule, change its copies in other files
too. Apply the guidelines to the text you write and the text it touches. Leave the rest
alone, even where it falls short, and
mention larger problems you notice to the human in a line instead of fixing them. A slight
imperfection is not worth an edit: change wording only when it would clearly help an agent
act better.

## Guidelines

Each guideline is a preference with good exceptions. Two are firm: consistent terms, and the scope of permissions.

Some text has readers besides agents: templates that other files copy verbatim, headings
that other files link to, and anything tools or tests parse, such as frontmatter. Keep it,
or change everything that depends on it.

### Consistent terms (firm)

An agent takes a different word as a hint that a different concept is meant. Synonyms make
it look for differences that don't exist, and an overloaded term makes it apply a rule in the
wrong place. Name each concept the same way everywhere. When two words mean the same thing,
use the one the project or the human already uses. When one word is used for two things,
split it. That much is firm. Define once the concepts that a newcomer wouldn't understand,
or that differ from their everyday meaning (in a glossary when several sections use them),
and use them exactly as defined.

### Start with why

An agent applies rules well when it knows their goal: it can tell whether a situation really
matches, handle cases the rules don't mention, and see when a rule doesn't fit. Bare rules
get applied literally, to situations that only look alike. Open a group of rules that serves
one purpose with a short statement of that purpose. Single rules rarely need their own
reason; give one only where the goal isn't obvious and the agent would likely misapply the
rule without it.

### One idea, one place

Copies of a rule drift apart, and the agent can't tell which one is current. State each idea
in one place and refer to it from others. A procedure that serves several uses is written
once. Keep duplication where it makes the control flow clearer, so the reader doesn't have
to jump away in the middle of a sequence of steps.

When you refer to another place, say why the reader needs it at this point, not just where
to look: "before writing to a client, read the API guide's 'Messages': it says what clients
may see" works better than "see the API guide". Where a mistake would be serious or can't be
undone, put the key point into the reference itself: "write for the client, without our
internal assessment (details in the API guide's 'Messages')".

### General rules over chains of exceptions

A list of cases covers only the cases someone thought of, and gives the agent nothing for
the next one. Prefer a general rule or a statement of purpose. Watch especially for:

- Chains of conditions, exceptions and exceptions to exceptions ("if A, do X; if B and not
  C, do Y; unless D, in which case…"). Find the purpose the chain protects, and state that
  instead.
- Lists of prohibitions ("never A, never B, never C"). Find the positive statement they
  surround ("do X").

Some exceptions are unavoidable. Keep a case when the general statement wouldn't predict it,
or when the agent would likely get it wrong without it.

### Resolve contradictions, name the tensions

When two rules disagree, an agent picks one more or less at random, often the one it read
last, or it stops to ask the human about something minor. Rules that prescribe different
behavior for the same situation, within a file or across files, usually come from a rule
changed in one place but not in its copy, or an exception added in one section that another
section doesn't know about. Remove such contradictions.

Some tensions are real: goals that pull in different directions, like the dimensions of a
code review, or speed and thoroughness. Leave them in, but name the tension, state the goal
that decides between them, and leave the weighing to the agent's judgement.

### Leave out what the agent would do anyway

Every rule costs context in every session, and a pile of minutiae narrows the agent's
judgement more than it helps. Leave out rules where you trust an Opus-level model to do the
right thing without them. That trust is your judgement. Is the right choice the obvious one,
or one of several reasonable ones? Does it follow from goals the instructions state, or from
one only the human knows? How costly is a wrong choice? What agents did in past runs is one
more input, worth as much as it covers: a rule for a rare case may simply not have come up,
and good behavior may have come from the human asking for it. When unsure, keep the rule.

### Avoid overfitting

A rule overfit to one incident costs context in every session, and pushes the agent to apply
it to situations that only look similar, instead of using its judgement. When a rule grows
out of one incident, state the class of problem it stands for, not the details of that run.
A rule that names a specific project, file or error message, or retells what happened once,
is a sign of overfitting: generalize it, or cut it when an Opus-level model would handle the
problem on its own. A specific example inside a general rule is fine. In instructions for
one project, project-specific rules are exactly right. And a rule that guards against a
severe problem stays, even if it looks specific.

### Judgement over thresholds

A number is easy to write, but it guesses at the real criterion, and the agent follows the
number where it misses the point. Prefer the judgement the number stands for: "escalate when
the change touches a major dependency the task doesn't need" works better than "escalate
when more than five packages change". A number can serve as an example or a rough guide.
Numbers that are real limits (timeouts, rate limits, page sizes, how many sub-agents run at
once) stay.

### Emphasis for what's severe

Capitals, MUST, IMPORTANT and bold make an agent apply a rule more broadly and rigidly than
intended, and when everything is emphasized, nothing stands out. State rules plainly, and
keep emphasis for the few where a mistake would be severe.

### Permissions keep their scope (firm)

Lists of what the agent may do without asking, and what it must never do, often record
someone's consent. Rewording or restructuring them is fine where it aids clarity. Their scope
stays the same: never widen a permission or weaken a limit without discussing it with the
human. Take care that generalizing doesn't widen one by accident ("may install Ruby and
Bundler" is not "may install what the project needs").

### Separate files earn their place

A separate file saves context, but the agent must decide to open it, may skim only its start
(some harnesses read just the first lines to judge whether a file is worth reading), and
loses the thread when steps jump between files.

- Extract a topic only when it is cohesive and has enough substance to outweigh the cost of
  an extra file: the agent's extra reading step, and the upkeep of another file. A few lines
  that some tasks don't need are cheaper to keep. Always-loaded files (`AGENTS.md`,
  `CLAUDE.md`) are where extracting pays off most, since they cost context in every session.
  Keep in the main file what most runs need, and keep sequences of steps together.
- Where the main file points to another file, say when to read it, and whether to read all
  of it.
- Open each separate file with what it covers, or a table of contents, so that a skim leads
  to a full read when the file is relevant.

### Different readers get their own copy

When instructions are split across files read by different agents (the main agent, its
sub-agents) or at different times (an always-loaded `AGENTS.md`, a skill loaded on demand, a
reference file that one step reads), each file must make sense to its own reader. A
sub-agent sees only its prompt and the files it is told to read, never the main agent's
instructions. Duplication across these files is intended. Watch for the opposite too: a term
or rule a reader relies on but never sees.

### Skill descriptions say what and when

A skill's description is loaded in every session and decides whether the skill gets loaded
at all. A description that summarizes the whole skill costs context everywhere, and tempts
the agent to act from the summary without reading the skill. Say what the skill does in
abstract terms, when it applies (including the phrases a user would say without naming it),
and where needed what it is not for, to tell it apart from similar skills. The skill's
steps, rules and categories belong in the skill.

## Streamlining pass

Run this when the human asks to streamline or tidy up instructions, typically after a larger
edit. Edits by agents tend to add, so look at the touched files as a whole, not only the
changed lines. Unless the human names other files, take the ones the session or branch just
changed, with the files they load or hand to other agents.

1. **Fresh eyes.** Whoever wrote a text reads its unclear sentences correctly. Have a
   sub-agent with fresh context, not a fork of yours, read the files in full and review them
   against this skill's intro and Guidelines section (give it this file's path; the rest of
   the skill is not for it). It checks what the files name against the project, edits
   nothing, and reports each finding with proposed wording and whether it would change what
   an agent does. Brief it with the paths and which agent reads each file, what
   the human wants from the pass (hygiene after an edit, if they didn't say), and the
   decisions the human made about these instructions, so it doesn't reopen them.
2. **Filter.** A review always finds something, and applying every finding makes
   instructions longer. Keep what clearly makes them shorter, clearer or more correct, check
   each one against the text yourself, and decide minor edits yourself: every edit shifts behavior a little, and behavior varies
   between runs and models anyway. Bring the human only what you are unsure of, or what
   only they can decide: a contradiction in what the agent should do, a rule whose reason
   you can't find (look for it in the commit that added the rule first), a change in when
   the agent asks the human, or any widening of a permission.
3. **Apply and report.** Apply what you kept, check that terms, references and headings
   still line up, and run the project's checks for these files, if it has any. Report what
   you applied in a short list, so the human can still object, and the decisions, each with
   the current text, your proposal and your recommendation. If the human asked only for a
   review, change nothing and report the same.

Then apply the decisions the human makes. Suggest another pass only after substantial
changes.
