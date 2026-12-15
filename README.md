# SIWES Tracker

A platform that matches SIWES students to placement opportunities using a clear, rule-based scoring system, with consent and privacy built in.

## What's in this repo

| Path                | What it is                                                                                                                           |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `src/`              | The web app (React + TypeScript). See "Code layout" below                                                                            |
| `supabase/`         | Database migrations and server functions (filled in from the next pull requests)                                                     |
| `docs/`             | BRD, technical architecture, workplan, and `Phase 0/` documents. **Start with `docs/Phase 0/00 Start Here - Phase 0 Overview.docx`** |
| `tools/phase0/`     | Scripts behind the Phase 0 documents and the expected test rankings                                                                  |
| `tools/wireframes/` | Script that builds the Phase 1 wireframe screens                                                                                     |

Phase 1 wireframes are on a shared design canvas (link available from the team).

## Getting started

You need **Node.js 20.19 or newer** (the team standard is in `.nvmrc`) and npm.

```
npm install        # once, and whenever package.json changes
npm run dev        # start the app at http://localhost:5173
```

Copy `.env.example` to `.env.local` when Supabase is added. Never commit `.env` files.

## Checks

The same checks run automatically on every pull request. A PR can't be merged until they pass.

| Command             | What it does                                             |
| ------------------- | -------------------------------------------------------- |
| `npm run typecheck` | TypeScript type check                                    |
| `npm run lint`      | ESLint, finds likely mistakes                            |
| `npm run format`    | Prettier, fixes formatting (`format:check` only reports) |
| `npm test`          | Unit tests (Vitest + Testing Library)                    |
| `npm run build`     | Production build                                         |
| `npm run check`     | All of the above, in order. Run this before you push     |

## Code layout

```
src/
  app/          app shell, routes, top-level pages
  features/     one folder per feature (e.g. consent, profile, opportunities)
  components/   shared UI building blocks (Button, Card, ...)
  lib/          supabase/ client, validation/ schemas
  index.css     Tailwind + design tokens (with contrast ratios)
  styles/       self-hosted font definitions
```

**All visual work follows [`UNVIBE.md`](UNVIBE.md)**; see `CLAUDE.md` for this project's fonts, tokens and colour rules. Use the design tokens (`bg-accent`, `text-fg-muted`, `rounded-md`, ...) instead of raw colour values. Import from `src` with the `@/` alias, e.g. `import { Button } from '@/components/Button'`.

## How we work

Nobody pushes directly to `main`. All changes go through pull requests.

1. Update your local `main`: `git checkout main && git pull`
2. Create a branch for the task: `git checkout -b yourname-short-task`
3. Commit your work, run `npm run check`, and push: `git push -u origin <branch>`
4. Open a pull request into `main` on GitHub and ask a teammate to review it.
5. After approval and green checks, merge the PR and delete the branch.

Keep pull requests small and focused on one task. Never commit `.env` files, keys or passwords.
