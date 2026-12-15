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
- **Spend words where the human's taste differs from what a strong model does anyway.** Leave
  out what it does by default. The whole file is loaded every time, so watch its length.
- **Keep the terms apart:** "taste" for the human, "judgement" for the model, "core tenets"
  and "preferences" for the two levels.
- **Agree with trim-code** where the two skills cover the same ground, so code written with
  this skill leaves less to trim.
- **Nothing from private or client code:** the repository is public.
- **Change principles from evidence:** a trial, such as a review of real merge requests,
  beats a paper review alone.
