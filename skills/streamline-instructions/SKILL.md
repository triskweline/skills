---
name: streamline-instructions
description: >-
  Makes reusable instructions for agents clearer and leaner: AGENTS.md, CLAUDE.md and
  similar rule files, skills, and the reference files and sub-agent prompts a skill keeps.
  Edits the files, and asks before changes that would alter what agents do. Use after
  substantial edits to such a file, when one has grown long, repetitive or contradictory,
  or when asked to streamline, tidy up, clean up, trim or dedupe instructions or a skill.
  Not for one-off prompts, such as a brief written for a single sub-agent, and not for
  code or documentation written for humans.
---

# Streamline instructions

Instructions for agents grow one incident at a time. Each fix lands where its author was
working, so ideas get repeated and drift apart, rules turn into chains of exceptions, terms
multiply, and the file costs more context while steering the agent less. The goal is
instructions an agent can follow with judgement: fewer rules, each group with its purpose,
named consistently, and without contradictions.

**The instructions** are the files you streamline, with the files they load or hand to
other agents, such as reference files and sub-agent prompts. The human usually calls this skill after a larger edit without saying more, as
hygiene: agents' edits tend to add, so streamline the touched files as a whole, not only
the changed lines.

## Guidelines

Each guideline is a preference with good exceptions: weigh it, and leave text alone when a
change wouldn't clearly help. Two are firm: consistent terms, and the scope of
permissions.

Some text has readers besides agents: templates that other files copy verbatim, headings
that other files link to, and anything tools or tests parse, such as frontmatter. Keep it,
or change everything that depends on it.

### Start with why

An agent applies rules well when it knows their goal: it can tell whether a situation
really matches, handle cases the rules don't mention, and see when a rule doesn't fit. Bare
rules get applied literally, to situations that only look alike. A group of rules
that serves one purpose should usually open with a short statement of that purpose. Single
rules rarely need their own reason; add one only where the goal isn't obvious and the agent
would likely misapply the rule without it.

### One idea, one place

Copies of a rule drift apart, and the agent can't tell which one is current. Prefer to state
each idea in one place and refer to it from others. A procedure that serves several uses is
written once. Keep duplication where it makes the control flow clearer, so the reader
doesn't have to jump away in the middle of a sequence of steps.

### Different readers get their own copy

When instructions are split across files read by different agents (the main agent, its
sub-agents) or at different times (an always-loaded `AGENTS.md`, a skill loaded on demand, a
reference file that one step reads), each file must make sense to its own reader. A
sub-agent sees only its prompt and the files it is told to read, never the main agent's
instructions. Duplication across these files is intended: don't merge it away. Look for the
opposite too: a term or rule a reader relies on but never sees.

### General rules over chains of exceptions

A list of cases covers only the cases someone thought of, and gives the agent nothing for
the next one. Prefer a general rule or a statement of purpose. Look especially for:

- Chains of conditions, exceptions and exceptions to exceptions ("if A, do X; if B and not
  C, do Y; unless D, in which case…"). Try to find the purpose the chain protects, and
  state that instead.
- Lists of prohibitions ("never A, never B, never C"). Try to find the positive statement
  they surround ("do X").

Some exceptions are unavoidable. Keep a case when the general statement wouldn't predict
it, or when the agent would likely get it wrong without it.

### Judgement over thresholds

A number is easy to write, but it guesses at the real criterion, and the agent follows the
number where it misses the point. Prefer the judgement the number stands for: "escalate
when the change touches a major dependency the task doesn't need" works better than
"escalate when more than five packages change". A number can stay as an example or a rough
guide. Numbers that are real limits (timeouts, rate limits, page sizes, how many sub-agents
run at once) stay.

### Emphasis for what's severe

Capitals, MUST, IMPORTANT and bold make an agent apply a rule more broadly and rigidly than
intended, and when everything is emphasized, nothing stands out. State rules plainly, and
keep emphasis for the few where a mistake would be severe.

### Consistent terms (firm)

An agent takes a different word as a hint that a different concept is meant. Synonyms make
it look for differences that don't exist, and an overloaded term makes it apply a rule in
the wrong place. Name each concept the same way everywhere. When two words mean the same
thing, pick the one the project or the human already uses. When one word is used for two
things, split it. That much is firm. Define once the concepts that a newcomer wouldn't
understand, or that differ from their everyday meaning (in a glossary when several sections
use them), and use them exactly as defined.

### Permissions keep their scope (firm)

Lists of what the agent may do without asking, and what it must never do, often record
someone's consent. Rewording or restructuring them is fine where it aids clarity. Their
scope stays the same: never widen a permission or weaken a limit without discussing it with
the human. Take care that generalizing doesn't widen one by accident ("may install Ruby and
Bundler" is not "may install what the project needs").

### Avoid overfitting

A rule overfit to one incident costs context in every session, and pushes the agent to apply
it to situations that only look similar, instead of using its judgement. Look for rules that
read like a fix for one incident: they name a specific project, file or error message, or
retell what happened in one run. Try to generalize them to the class of problem they stand
for, or cut them when an Opus-level model would handle the problem on its own. A specific
example inside a general rule is fine. In instructions for one project, project-specific
rules are exactly right. And a rule that guards against a severe problem stays, even if it
looks specific.

### Trim what the agent would do anyway

Every rule costs context in every session, and a pile of minutiae narrows the agent's
judgement more than it helps. Cut rules where you are confident that an Opus-level model
would do the right thing without them; for a sub-agent prompt, think of the smaller model it
may run on. When unsure, leave the rule. Don't judge a rule by whether recent runs needed
it: a rule for a rare case is supposed to sit unused most of the time.

### Separate files earn their place

A separate file saves context, but the agent must decide to open it, may skim only its
start (some harnesses read just the first lines to judge whether a file is worth reading),
and loses the thread when steps jump between files.

- Extract a topic only when it is cohesive and has enough substance to outweigh the cost of
  an extra file: the agent's extra reading step, and the upkeep of another file. A few lines
  that some tasks don't need are cheaper to keep. Always-loaded files (`AGENTS.md`,
  `CLAUDE.md`) are where extracting pays off most, since they cost context in every
  session. Keep in the main file what most runs need, and keep sequences of steps together.
- Where the main file points to another file, say when to read it, and whether to read all
  of it.
- Open each separate file with what it covers, or a table of contents, so that a skim leads
  to a full read when the file is relevant.

### Resolve contradictions, name the tensions

When two rules disagree, an agent picks one more or less at random, often the one it
read last, or it stops to ask the human about something minor. Look for rules that prescribe
different behavior for the same situation, within a file and across files. Typical sources
are a rule changed in one place but not in its copy, and an exception added in one section
that another section doesn't know about. Remove such contradictions.

Some tensions are real: goals that pull in different directions, like the dimensions of a
code review, or speed and thoroughness. Leave them in, but name the tension, state the goal
that decides between them, and leave the weighing to the agent's judgement.

### Instructions match the project

Instructions rot when the project changes under them: a path moves, a command is renamed, a
tool is replaced, a referenced section disappears. An agent that follows a stale rule fails
or improvises. Check that the files, commands, scripts and skills the instructions name
still exist and do what the text says.

### Skill descriptions say what and when

A skill's description is loaded in every session and decides whether the skill gets loaded
at all. A description that summarizes the whole skill costs context everywhere, and tempts
the agent to act from the summary without reading the skill. A description should say what
the skill does in abstract terms, when it applies (including the phrases a user would say
without naming it), and where needed what it is not for, to tell it apart from similar
skills. The skill's steps, rules and categories belong in the skill.

## Steps

### 1. Gather findings in a fresh sub-agent

Whoever wrote a text, or arrives with a picture of what it should say, reads its unclear
sentences correctly and misses the gaps. So the findings come from a sub-agent with fresh
context, not a fork of yours. Brief it with:

- the paths of the instructions (the ones the human names, or else the ones the session or
  branch just changed, or else the project's `AGENTS.md` and `CLAUDE.md`), and which agent
  reads each file, when
- what the human wants from this pass, in their words; if they didn't say, that it is
  hygiene after an edit
- the decisions the human made about the instructions, stated as what was decided, not why,
  so the sub-agent doesn't reopen them
- the intro and the Guidelines section of this skill, verbatim

Tell it to read the instructions in full, check what they name against the project, edit
nothing, and report each finding with its location, the guideline, a proposed change in
concrete wording, and whether the change would alter what an agent following the
instructions does.

### 2. Sort the findings

A review always finds something, and applying every finding makes instructions longer and
more specific, the opposite of the goal. Keep the findings that clearly make the
instructions shorter, clearer or more correct, and drop the rest. Check each kept finding
against the text yourself before you act on it.

Apply what you are confident improves the instructions without changing what the agent would
do in ways that matter. Every edit shifts behavior a little, and behavior varies between
runs and models anyway, so a small shift is no reason to ask: decide minor edits yourself.
Bring the human changes whose effect you are unsure of, and decisions only they can make, such as resolving
a contradiction in what the agent should do, cutting a rule whose reason you can't find
(look for it first, for example in the commit that added the rule), or changing when the
agent asks the human.

### 3. Apply and report

If the human asked only for a review, change nothing: run the project's checks for these
files, if it has any, and report what you would apply and the decisions. Otherwise apply
what you sorted as safe, check that terms, references between files and headings still line
up, and run the checks. Report:

- what you applied, as a short list, so the human can still object
- the decisions for the human, each with the current text, your proposal and your
  recommendation

Apply the decisions the human makes. One pass is the default. Run another only after
substantial changes, and stop when the findings get minor.
