# The report, and the human's replies

The main agent reads this file at step 5, and again when the human replies and it can no
longer see it. The format is strict; don't write it from memory.

## Step 5: report

If another skill called you, hand this report back to it; it shows the report to the human
as you wrote it. Otherwise give it to the human.

Write the report for the human, in their words, not this skill's: no "outcome", "balance",
"pass" or "scope". Keep it compact, so that what the human must decide or check stands out:
each item gets one line, and each reason its core in a few words. The human can ask for
more. It looks like this:

```markdown
## Trim: delay notices (a1b2c3d)

*Applied so far: −4 concepts · −86 lines of logic*

### Open decisions

🟨🟨🟨🟨  **R12 · Expensive requirement:** "undo send" is 40% of the diff. *Lean: drop it, medium.*  
🟨🟨⬛⬛  **R9 · Unused opportunity:** the delay report could reuse `Flight#late?`. *Lean: yes, the report stops counting cancelled flights as late, medium.*

*Reply `apply R9` to follow a lean, or `discuss` to go through the decisions one at a time.*

### Simplified, with trade-offs

🟩⬛⬛⬛  **R3 · Cancelled flights get no delay notice.** They already get the cancellation mail. *Confidence: high.*  
🟩⬛⬛⬛  **R7 · A flight without an airline raises an error instead of showing "–".** No such flight since 2019. *Confidence: medium.*

*Reply `undo R3` to revert one.*

### Simplified, behavior unchanged

🟩🟩🟩⬛  **R2 · One late-flight rule** (changes `flight.rb`, `flight_status_job.rb`)  
🟩🟩⬛⬛  **R4 · No CSV export**  
🟩🟩⬛⬛  **R5 · No separate job** (changes `flight_status_job.rb`)  
🟩⬛⬛⬛  **R10–R14 · Dead guards and comments**  
🟩⬛⬛⬛  **R1 · Bug fixed:** a delay of exactly 5 minutes sent a notice
```

- **The heading** names the diff. The italic line below it counts what you applied: the
  concepts and lines of logic it removed. Open decisions don't count yet.
- **Three sections,** in this order, empty ones left out. Nothing else goes into the report:
  no tests, no ideas not pursued, no duplicates outside the scope. No tables, and no emojis
  in headings.
- **Each item is one line:** its size bar, two no-break spaces (U+00A0), the code and title
  in bold with `·` between them, then a sentence, then any comment in italics. Every line
  but the last of a section ends with two spaces, a Markdown line break. Small ideas of one
  kind share a line, with a range like R10–R14.
- **The size bar** has four squares: 🟨 for what a decision could cut, 🟩 for what was cut,
  ⬛ for the rest. One: a few lines, no concept. Two: a concept, or a noticeable part of the
  diff. Three: a duplicate gone, or several concepts. Four: a large share of the diff, or a
  core concept. Within a section, the largest come first, except for trade-offs.
- **Open decisions:** the title starts with the kind: *Unused opportunity* (a duplicate, or
  existing code the diff could reuse), *Expensive requirement*, *Questioned agreement*, or
  *Risky simplification* (like a fallback old data may need, or a protective check). Then
  what it is about, and your lean in italics with the consequence the human most needs to
  know and its strength, strong or medium. If no short lean would be honest, write
  *Lean: see `discuss`*.
- **Simplified, with trade-offs:** the title says what behaves differently now, the sentence
  why that is acceptable, and the existing code it changed, in parentheses. At level
  aggressive, name the assumption. End with *Confidence: high* or *Confidence: medium*.
  Order these by the harm if you were wrong: silent before loud, existing features before
  the diff's own code. Add to the reply line which undos depend on each other ("undo R7
  also undoes R9") and which would have to be merged with later ideas.
- **Simplified, behavior unchanged:** the trims and certain bug fixes, with the existing
  code each changed in parentheses. A bug fix's title starts with "Bug fixed:", and its
  sentence names the input that triggered it. A rule kept in two forms is an item of its
  own.

End with the history taken out of comments, as a paragraph starting with **For the commit
message:**, if there is any.

## Step 6: the human replies

The human replies with codes: `apply R9` to follow your lean, `apply R9B` for another way,
`undo R3`, `discuss`, or none. Nothing more is executed until then.

When the human replies `discuss`, go through the open decisions one at a time, largest
first. Before the first, read `references/going-through-items.md` in this skill's folder, in
full. It says how to number, present and track the items. Keep following it for every item,
and read it again if you no longer have its full text, e.g. after the conversation was
summarized. Each gets a heading with its kind, like "Unused opportunity: the delay report
could reuse `Flight#late?`", the situation and what it costs in a short paragraph, its
options with their codes (a duplicate's ways back: R9A drop the detail, R9B unify, R9C
accept the duplicate), and your lean. Where your lean would be weak, say what the decision
hinges on, and which way you'd go if the human doesn't know either.
