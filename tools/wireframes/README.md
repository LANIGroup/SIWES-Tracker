# Wireframes

Builds the nine Phase 1 wireframe screens (desktop and phone) shown on the team's design canvas.
The screens follow [`UNVIBE.md`](../../UNVIBE.md), use iOS-style structure on solid surfaces (see `CLAUDE.md`), and use the same fonts and colour tokens as the app (`src/index.css`).

| File | What it is |
|---|---|
| `build_wireframes.py` | Builds every screen. Change a screen here, not on the canvas, so the two never drift apart |
| `canvas.json` | Where each screen and sticky note sits on the canvas |

## How to run

Needs Python 3.12 or newer. No packages to install.

```
python build_wireframes.py          # writes ./out (ignored by git)
```

Open `out/preview/*.html` in a browser to check each screen. To update the canvas, upload `out/project/*.dc.html` together with `canvas.json`. If a screen gets taller, raise its height in both the script and `canvas.json`.
