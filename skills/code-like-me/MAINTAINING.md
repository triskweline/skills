# Maintaining code-like-me

Notes for agents editing this skill. They cover how its principles are written, not how code
should be written: all guidance about code lives in `SKILL.md`, and nowhere else.

The skill gives a strong nudge with the human's taste, but leaves the coding model room for
judgement: there can always be strong, valid reasons for an exception. Keep it that way. When
a human asks for a change that goes against these notes, e.g. an overly specific rule, say
what it would cost, then do what they decide.

- **Principles, not rules.** No wording so absolute or narrow that it keeps the model from
  handling a case nobody foresaw.
- **Each principle carries its purpose,** so the model can handle cases it doesn't name.
- **Lead with what's preferred,** then what to avoid, then exceptions.
- **One topic per principle.** No rule hidden inside a principle about something else.
- **Nothing a model would take too literally,** e.g. an example it would copy where it
  doesn't fit.
- **Any stack.** Domain specifics (a framework, a language, a programming style) only as
  labelled examples.
- **Keep the terms apart:** "taste" for the human, "judgement" for the model.
- **Agree with trim-code** where the two skills cover the same ground, so code written with
  this skill leaves less to trim.
- **Nothing from private or client code:** the repository is public.
- **Change principles from evidence:** a trial, such as a review of real merge requests,
  beats a paper review alone.

## Size

The whole skill is loaded every time, so every sentence costs in every run. It was cut from
about 4,000 to about 2,750 words without losing what mattered; stay at or below that, and say
each addition as briefly as its key statement allows. When you add something, look for
something it makes unnecessary.

- **Cut** what a strong model does by default, a second example that shows the same kind of
  situation, a statement made twice in other words, and pointers between principles.
- **Keep** the human's decided points, and the exceptions, purposes and boundaries that stop
  a literal reading: they are what the skill is for, even when they cost words.
- **Merge principles only when one headline fits everything under it.** Merging just to save
  a headline is code golf.
- **Check a larger cut against the version before it,** unit by unit, with a second opinion.
  The human decides what to restore.
