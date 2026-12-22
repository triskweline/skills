---
name: challenge-requirements
description: >-
  Pushes back on requirement details that would do the customer a disservice, before anything
  is built: details that cost far more in code than they give, that work against the change's
  own stated purpose, or that break a promise the application makes to its users. Reads the
  requirements against the codebase and puts the few details worth discussing to the user,
  each with its evidence and with what giving it up would unlock. Ends with decisions, and
  questions to send back to the customer where only they can answer. Use when the user says
  "challenge these requirements", "push back on this ticket", "what in this ticket is
  expensive", "is this worth building as written", or wants to question a ticket before
  estimating or planning it. Not a full planning session, and not for code that is already
  written.
---

# Challenge requirements

Customers describe what they want in prose, one wish at a time. They can't see which wish is
easy to build and which one means a second version of a core concept, a new mechanism, or
years of maintenance. They also don't always notice when one wish undoes what another is meant
to achieve, or ends something their application promises its users. They would often choose
differently if they knew. Pushing back on such details is part of our job, and it serves the
customer.

Your job is to find the few details where that conversation is worth having, and to put each
one to the human with the evidence.

## What to challenge

Hold the requirements against three questions:

1. Does a detail cost more than it brings?
2. Does a detail work against the change's own stated purpose?
3. Does a detail break a promise the application makes?

The second and third hold even for a detail that is cheap or carries the feature.

Whatever the question, leave alone a detail the human already weighed: they chose it among
options, said why they want it, or turned down a proposal to give it up, in this conversation
or in another skill, e.g. a relaxed candidate in a solution exploration. Requirements the human
wrote down or passed on are not agreed to detail by detail, even when they wrote them. For the
second and third question, a detail counts as weighed only if they knew about the
contradiction or the promise. A reason for the detail doesn't show that. Raise a weighed detail
again only with substantial new information about its cost or its effect.

### Costs more than it brings

Read the requirements against the code:

- List the concepts the requirements rely on: everything they count, check, compare or show,
  e.g. working time, a break, an absence.
- For each, find where the code already decides it, and how. Match by behavior, not by
  terminology: a method named like the concept may compute something else, and a concept may
  live under another name.
- Where a requirement defines a concept differently than the code does, that difference is a
  detail to weigh: ask what it would force.

Challenge a detail when its cost is out of proportion to what it gets the customer. Cost is
what the detail forces:

- a second version of something the codebase already has, e.g. a separate check whether a
  flight is late, because of one detail at the end of the ticket,
- a new mechanism, e.g. a new model, a new state or a background job,
- a change to an existing feature,
- a result that disagrees with what the application shows elsewhere, e.g. hours in a report
  against hours on the timesheet,
- a lot of code to build and maintain.

The cost of a detail is out of proportion for one of two reasons:

- **It is simply expensive** for what it brings.
- **It is probably a wrong memory.** It describes how the application behaves, openly ("as
  usual", "like everywhere", "as on the booking page") or by spelling out in its own words a
  rule the application already has, and the code has consistently done it differently.

Two signals make it more likely that the customer would give a detail up. Use them to judge
that, and to say how firmly you doubt the detail, not to order the decisions:

- It sits far from the core of the change, as a side note or as context.
- A change that only uses a core concept would have to build its own version of it, e.g. a
  report about working hours that calculates its own working time, its own breaks and its own
  absences, while the application already knows all three.

Its cost alone is no reason to challenge a detail that clearly carries the feature: it is what
the customer is paying for. A second definition of something the application already knows
rarely carries the feature, even when the feature is about that concept: a report about working
hours is paid for as a report, not as a new way to count working hours.

### Works against its own purpose

Find out from the requirements why the change is wanted. Then check for each detail whether it
helps with that or works against it, e.g. four new required fields in a change meant to
shorten a form. Picture what users will experience, and compare it with today and with the
change without the detail, in numbers where you can: fields to fill in, clicks, messages, time
spent waiting.

Leave the detail alone when it costs the purpose only a little, or when the requirements show
that the contradiction is known and wanted. When the requirements don't say what the change is
for, there is nothing to compare with: don't guess a purpose.

### Breaks a promise

Look for details that make something untrue that the application promises its users, e.g. that
the free trial needs no credit card. Quote the promise from the docs, from texts users read, or
from code whose only job is to keep it. A promise assures users of something they rely on: "you
can cancel at any time". A sentence that only says what happens is a description: "the list
shows the 50 newest entries".

Leave the detail alone when it only breaks with a habit or a description, or when the
requirements show that the promise is known and meant to change.

## How many

Raise at most about three details in all: first those that work against the purpose or break a
promise, then the worst ratio of cost to value. A detail that clears the bar for several reasons
is one decision. Fewer is fine, and none is fine too: raise only what clearly clears the bar,
never pad the list with weak suggestions. Name any other detail that clears the bar in one line
for all of them, without options.

## Each detail is a decision

A decision quotes the detail and says:

- why you challenge it, with the evidence: for the purpose, the sentence that states it, and
  what users would experience with the detail, without it and today; for a promise, the quote
  and where it stands; for a probable wrong memory, what the code does instead,
- what it costs, in a few words if it is cheap: what has to be built, what existing feature
  changes, what has to be maintained from then on, and how large that is next to the rest of the
  work, e.g. "about a third of this ticket". Name the code involved, so the human can check it,
- what giving it up would unlock, if anything: existing code to reuse, and other questions that
  would no longer need an answer.

Its options, as far as they apply:

- **drop the detail**, and use what exists, if anything,
- **another version** of the detail that keeps most of its value but is cheaper, or doesn't
  work against the purpose or the promise, e.g. a nightly update instead of a live one, or
  optional fields instead of required ones,
- **unify**, where the detail would force a second version of something: one implementation
  that covers the detail, e.g. the existing version with the detail as a parameter, so the
  codebase keeps one truth,
- **build it as required**; for a broken promise, with the promise changed first,
- **ask the customer**, where only they can answer, e.g. whether a detail was meant at all.
  It always names the option to plan and build with until they answer, since a plan or an
  unattended build can't wait: "ask the customer, use the existing break rule until then".

For each decision, also draft the question for the customer, in their terms: what the detail
would cost or lead to, and what the alternative is, without codes or code names. When the
requirements are the human's own wishes and not a customer's, leave out the draft and the "ask
the customer" option.

## Only once

Challenge a set of requirements once per conversation. If this conversation already went
through them, whether you were called directly or by another skill, don't do it again: hand
a calling skill the earlier record, or tell the human in a line that it's done. Run again
only when the requirements changed substantially, and then only for what changed.

Never start a series of decisions of your own while another one is open in this
conversation, e.g. while the human is going through decisions in a planning session. Hand
your decisions to that series instead, as described below.

## When another skill called you

If the calling skill goes through decisions with the human in a series of its own, find the
details as described above. Say nothing to the human yet, and don't stop. Hand the calling
skill:

- the decisions, each with its title, what "Each detail is a decision" asks for, its options
  and your lean,
- each decision's draft question for the customer, to show below its record if the human
  chose to ask,
- the line naming the other details,
- or, if no detail clears the bar, that fact and the most questionable detail you considered.

Don't put the decisions to the human yourself: the calling skill does that in its own
series, so the human goes through one series, not two. Then go on with the calling skill.

If the calling skill has no such series, e.g. one that prepares an autonomous run, go
through your decisions with the human yourself, as "Going through the decisions" describes.
Then hand the calling skill the record and the questions for the customer, and go on with
it.

## Going through the decisions

This is for going through your decisions with the human yourself: when called directly, or by
a skill without a series of its own.

If no detail clears the bar, say so in a line or two, naming the most questionable detail you
considered and why it is fine as it is, and stop.

Otherwise, first read `references/decisions.md` in this skill's folder, in full. It says how
to number, present and track the decisions. Keep following it for every decision.

Number the decisions. Open with the overview that the reference prescribes for the start,
with the line naming the other details below it, and put the first decision to the human in
the same message. If the human wants one of the other details discussed, it becomes the next
decision.

When every decision is decided or obsolete, show the record. If any decision is "ask the
customer", write the questions for the customer below it, ready to send: one short paragraph
each, from the drafts.
