# SIWES Tracker

A platform that matches SIWES students to placement opportunities using a clear, rule-based scoring system, with consent and privacy built in.

## What's in this repo

| Path | What it is |
|---|---|
| `SIWES_Full_BRD.docx` | Business Requirements Document: what the platform must do and why |
| `Siwes Technical Architecture..docx` | Technical architecture: planned stack and system design |
| `SIWES Platform – Workplan & Roadmap to Completion.docx` | Workplan: phases, deliverables and order of work |
| `Phase 0/` | Phase 0 documents. **Start with `00 Start Here - Phase 0 Overview.docx`.** |

Phase 1 wireframes are on a shared design canvas (link available from the team).

## Planned stack

React + TypeScript + Vite, Tailwind CSS, Supabase (Auth, Postgres with row-level security, Storage, Edge Functions), GitHub Actions.

## How we work

Nobody pushes directly to `main`. All changes go through pull requests.

1. Update your local `main`: `git checkout main && git pull`
2. Create or switch to your branch: `git checkout -b yourname/short-task` (or your own branch)
3. Commit your work and push the branch: `git push -u origin <branch>`
4. Open a pull request into `main` on GitHub and ask a teammate to review it.
5. After approval, merge the PR, then delete the branch if it is finished.

Keep pull requests small and focused on one task. Never commit `.env` files, keys or passwords.
