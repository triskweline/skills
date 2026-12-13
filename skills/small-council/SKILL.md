---
name: small-council
description: >-
  Asks two independent sub-agents, ideally on two different models, to weigh in on the
  question or decision at hand, then weighs their opinions against the agent's own view
  before answering. Use when the user says "small council", "ask a pair of sub-agents",
  "let other models weigh in" or "what would another model say". Not a code review of a
  finished change, and not for questions with one obvious answer.
---

# Small council

Ask a pair of fresh sub-agents, not forks of your context, to weigh in on the question at
hand. If your harness offers several models, give each a different one, e.g. Opus and
Fable. Their opinions are worth something only when independent, so brief both the same
way: the question, the material to read themselves, and the options, without your lean or
the human's. Name the decisions the human already made, each with the concerns already
weighed: a sub-agent may reopen one for a major concern that is not among them, not for a
minor one. You are the third voice and the one who reconciles them, so settle your own view
before you read theirs.

Check their claims against the material before you pass them on. Where they disagree on a
point that decides the question, with each other or with you, send each the other side's
argument on that point and ask for a reply. Then tell the human briefly where the three of
you agree, where you differ and who you think is right, and your view now, with what changed
it. Say so if both ran on the same model.
