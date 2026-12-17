# SIWES Tracker: notes for AI coding tools

Read `README.md` for the stack, commands and folder layout. The rules below are the ones that
are easy to get wrong.

## Visual design: follow UNVIBE.md

Every screen, component, style and piece of UI copy must follow [`UNVIBE.md`](UNVIBE.md).
It is not optional. In short: no eyebrow labels, no middot pills, no gradients, no thick left
borders, no decorative 01/02 numbering, no banned fonts, cool palette that passes WCAG AA,
brand colour only for the one main action, about three corner sizes, subtle motion that respects
reduced motion, and plain copy (buttons are verbs that name the result).

This project's decisions under those rules:

- **Definition of quality:** reads like a trustworthy official record, and lets an HR officer
  trust a ranking and its reasons in ten seconds.
- **Fonts:** Alegreya Sans (body, UI) and Alegreya (headings), self-hosted in `public/fonts/`.
  Chosen for a scholarly, human voice and because they render Yoruba and Igbo names
  (ẹ ọ ṣ with tone marks) and ₦ in the same face. Do not switch to a font that lacks these;
  check coverage first.
- **Tokens:** defined once in `src/index.css` with their contrast ratios. Use the token classes
  (`text-fg`, `text-fg-muted`, `bg-bg`, `bg-surface`, `border-line`, `border-line-strong`,
  `bg-accent`, `text-danger`, `rounded-sm|md|lg`, `text-small|body|h3|h2|h1`, `nums`), never raw
  hex values. Any new colour needs its ratio calculated and written next to it.
- **Accent `#0B6B4F`:** only the main action on a screen and focus rings.
- **No shadows on cards.** Edges come from `border-line`.
- **Scores and numbers in columns:** use the `nums` utility (tabular figures).
- **Layout: iOS-style structure, solid surfaces.** Large page titles, grouped inset lists (rows
  split by inset hairlines), a bottom tab bar on phones, bottom sheets for quick detail,
  segmented controls, switches for on/off choices. **No Liquid Glass**: no translucent or
  blurred panels, because contrast can't be guaranteed and budget phones slow down. The
  current tab in a tab bar is ink and bold, not the accent. The wireframes in
  `tools/wireframes/` show each pattern.
- **One approved glass exception (phones only):** the floating tab bar is a clear-glass capsule
  with a separate round glass search button beside it, like iOS. Nothing else is glass. Labels
  and icons stay ink, and the glass falls back to solid white when the phone asks to reduce
  transparency or the browser has no backdrop blur. Three tabs each: students get Profile,
  Placements, Applications; employers get Dashboard, Placements, Organisation. Settings live
  inside Profile or Organisation. Search is per role: students search placements, employers
  search candidates and placements. Bottom sheets cover the tab bar while open.

Before calling UI work done, run the finish checklist at the end of `UNVIBE.md`.

## Workflow

- Never push to `main`. Work on a branch and open a pull request.
- Run `npm run check` before pushing. CI runs the same checks.
- Do not add AI attribution lines (for example "Co-Authored-By: Claude" or "Generated with …")
  to commits or pull requests.
- Never commit `.env` files, keys or passwords. Only the Supabase URL and anon key may reach the
  browser.

## Data and privacy

- Use synthetic data only (see `tools/phase0/` and `docs/Phase 0/`). No real student data.
- Matching is deterministic and rules-based. Weights and bands are configuration, not code.
