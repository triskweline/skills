# Skill plaques

Each skill is shown as a plaque, like an ability in an old-school fantasy RPG: a brass frame
around a painted illustration, with the skill's slash command on a dark nameplate. This file
says how plaques are made, and what to do when a skill is added or renamed, or its art changes.

| Plaque | Where it's shown | PNG size | Shown at |
| --- | --- | --- | --- |
| `index.png`, the small plaque: art on the left, name on the right | The skill lists in the root README | 468 × 70 | height 35 |
| `heading.png`, the large plaque: art above, name below | The heading of the skill's own README | 936 × 488 | height 244 |

Plaques are stored at twice the size they are shown at, so they stay sharp on high-density
screens.

## What's where

- `plaques/<skill>/`: one folder per skill, named like its folder under `skills/`. It holds
  the art (`index-art.png`, `heading-art.png`) and the plaques rendered from it (`index.png`,
  `heading.png`). Everything about one skill's plaques lives here, so a rename moves one
  folder, and a removed skill takes its folder along. The art lives outside `skills/` on
  purpose: installing a skill copies its folder, and nobody needs the images there.
- `cover.webp`: the cover at the top of the root README, stored at 800 px wide and shown at
  400, WebP to keep its transparent corners at a quarter of a PNG's size.
- `toolkit/`: the scripts. `render.cjs` composes art, frame and name into the plaques.
  `integrate.py` puts the plaques into the READMEs, and with `--check` verifies they are
  there. `frames/` holds the blank frames, and `plaque.css` the design they're drawn from:
  read `toolkit/frames/README.md` before you change the design or size of the plaques.

`tests/test_plaques.py` fails when a skill has no plaques, a README doesn't show them, or a
plaque folder lacks its art or has no skill of that name.

## Rendering

Rendering needs Node.js, Liberation Mono Bold (the `fonts-liberation` package on Debian and
Ubuntu) and the Chromium build Playwright pins. Making art files needs ImageMagick. Another
browser renders slightly different pixels, so a re-rendered plaque would no longer match its
neighbours exactly. Set up once, from the repository root:

```sh
(cd artwork/toolkit && npm ci && npx playwright install chromium)
```

Then render and integrate one skill, or all of them without a name:

```sh
npm --prefix artwork/toolkit run render -- <skill>
python3 artwork/toolkit/integrate.py <skill>
```

The renderer fills each art window from the center of the whole art file, cropping what
doesn't fit its aspect ratio. It refuses heading art smaller than the window. Look at both
plaques at their display size: the small art should read at a glance.

## Adding a skill

1. Write its `README.md` with a plain heading, `# /<skill>`, and its entry in the root
   README, as for any skill (see `AGENTS.md`). The entry is a line with only a plain link,
   `[/<skill>](skills/<skill>)`, then a line with the description, ending in
   `<br clear="left">`. On GitHub the plaque floats left with the description beside it,
   and the `<br>` starts the next entry below the plaque.
2. Get the art (see [Art](#art)).
3. Render and integrate the skill. `integrate.py` replaces the heading and the entry's link
   text with the plaques.

## Renaming a skill

The art stays. Move `plaques/<old>` to `plaques/<new>`, set the README heading to
`# /<new>` and the entry's link to `skills/<new>`, then render and integrate `<new>`. Both
plaques carry the slash command, so both must be rendered again. If the rename changes
what the skill is about, ask the human whether the art should change too.

## Art

You can't paint the art yourself. Write the prompt and give it to the human, who generates
the image with a tool of their choice and gives you its path. Read the skill's README first,
and pick one motif that says what the skill does, readable as a silhouette at thumbnail size.

> Paint a compact medieval fantasy game illustration for /[skill name], a skill that
> [what it does in one short sentence]. Use [one recognizable object or action] as the
> unmistakable focal point. Show [one or two visual details that convey the effect]. Make
> the subject's silhouette readable at roughly 38 × 29 px. Leave room around the subject
> for both a 4:3 thumbnail and a wide 2.5:1 crop. Use saturated blocks of color, dark
> contours, warm highlights and illuminated manuscript textures, in the style of the
> attached references. Keep the artwork full bleed. No lettering, borders, badge, logo or
> watermark. At least 1200 × 500 px.

Ask the human to attach two existing art files as style references, e.g.
`plaques/trim-code/heading-art.png` and `plaques/slow-down/index-art.png`.

From the image they give you, make both art files:

- `heading-art.png`: at least 904 × 364 px, about 2.5:1. Crop from a larger image; never
  enlarge a small one.
- `index-art.png`: about 4:3 (76:58), a tight crop around the subject, around 425 × 324 px.
  If the wide image loses its subject at that size, ask for a separate, tighter image with
  the same motif.

Crop with ImageMagick, e.g. `convert wide.png -crop 1122x458+0+40 +repage -strip
heading-art.png`. Keep `-strip`: without it, ImageMagick writes color chunks (gAMA, cHRM)
that make the browser render the art darker.
