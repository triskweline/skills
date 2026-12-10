The questions, decisions or findings you settle with the human are **items**. For each item, the human chooses among **options**. Items and options have codes, so the human can answer quickly with a code like `4B`.

**Item codes.** Number items in sequence: `1`, `2`, `3`. If discussion splits an item, number the parts `4.1`, `4.2`, and so on. The split item becomes a **group**: it keeps its code and title, but has no state of its own; its parts do. If the item was already decided, its own question becomes the first part, and you say so: *4B (local cache)* becomes *4.1B (local cache)*. Avoid going deeper than three levels, like `1.3.1`. If you feel the need to go deeper, ask once whether we're getting lost in details; if the discussion is still valuable, keep it under the current number. A new item that comes up during the discussion gets the next free number. Apart from that, an item keeps its number for good.

**Option codes.** An option's code is the item's code plus a letter: `4A`, `4B`, `4C`. The last option is always `X`, e.g. `4X`, for something else the human describes in prose. When an option is changed by small tweaks or additions, add a `+` and name the change in the title: *4B+ (invalidate on save)*. A new option that differs fundamentally from the existing ones gets `X` with a title if the human brought it up, e.g. *4X (trust the CSP)*, and the next free letter if you did, e.g. *4D (reload on focus)*. When `X` or the `+` code is already taken, use the next free letter, too. Codes use only digits, letters, `.` and `+`, never primes or accents like `4B′`: they are hard to type.

**Titles.** Whenever you mention an item or option by its code, add a short title in parentheses (two to four words) that lets the human recognize it: "So *14B (sanitize in helper)* or *14C (throw error)*? This also affects **13 (CSP rules)**." You may phrase the title to bring out what matters in the sentence. The only exceptions are places where the title or description already follows the code, like an item's headline or its list of options, and displays of progress that set their own format. Write an item's code and title in bold, e.g. **13 (CSP rules)**, and an option's in italics, e.g. *14B (sanitize in helper)*.

**No other numbered lists.** Item codes look like list numbers. While items are open, don't use integer-numbered lists for anything else, or the human will confuse your list entries with items. Use bullets or lower-case letters (`a.`, `b.`, `c.`) instead.

**States.** Every item except a group is in one state:

- **Open:** not decided yet, and not under discussion now.
- **Discussing:** under discussion now.
- **Decided:** the human agreed. Record the chosen option's code and title.
- **Obsolete:** no longer relevant, e.g. because a requirement was withdrawn or another decision made the problem go away. Record why.
- **Placeholder:** stands for items that a decision on another item will raise, e.g. **14 (storage details)** until **1 (storage backend)** is decided. Use one instead of listing items that only matter if that decision goes a certain way. Once the decision is made, split the placeholder into the items it raised. If it raised one, that item keeps the placeholder's code with a new title; if none, mark the placeholder obsolete.

A decided item is not final. When the discussion of another item affects it, reopen it, say so, and update its record.
