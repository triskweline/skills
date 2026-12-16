# Blank plaque frames

The frames are the parts every plaque shares: brass trim, the bevel around the art window
and the empty nameplate, at 2× resolution. The art window and the area outside the rounded
corners are transparent. `../render.cjs` places a skill's art behind its frame, centered
and cropped to fill the art window, and writes the skill's slash command on the nameplate.

| Frame | PNG size | Art window `x, y, w, h` | Nameplate `x, y, w, h` |
| --- | --- | --- | --- |
| [index-frame.png](index-frame.png), the small plaque | 700 × 100 | 9, 9, 108, 82 | 117, 3, 580, 94 |
| [heading-frame.png](heading-frame.png), the large plaque | 936 × 488 | 16, 16, 904, 364 | 16, 384, 904, 96 |

Coordinates are in pixels from the top left.

## Changing the design

The frames are drawn from `../plaque.css`, and the small plaque's diamond in
`../render-frames.cjs`. After changing either, redraw the frames, then render every plaque
again, from the repository root:

```sh
npm --prefix artwork/toolkit run render:frames
npm --prefix artwork/toolkit run render
python3 artwork/toolkit/integrate.py
```

The slash command's font, size, letter spacing, colors and shadow, and the large plaque's
diamonds, are drawn in `drawPlaque` in `../render.cjs`. If a plaque's size changes, also
change `expected` in `../render.cjs`, `SIZES` in `../integrate.py`, and the size tables here
and in `artwork/README.md`.
