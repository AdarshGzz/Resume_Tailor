# AGENTS.md

This repo is the JD-specific ATS resume flow.

## When the user pastes a job description

Read `SKILL.md` and follow it step by step. It is the source of truth for the
workflow, honesty rules, approval gate and format rules.

- `original_resume/` holds the user's original `.tex`. It is the constant,
  immutable master: format, structure, fonts, font sizes, font style, spacing,
  section gaps and content length are final. Never edit, move or overwrite it.
- `project_galary/projects.md` is the only project pool. Pick at most 3 projects
  per JD and obey its accuracy/status note.
- `applications/` holds per-job output (`resume_*.tex`, `resume_*.pdf`,
  `keywords.txt`, `notes.md`, optional `qa/`).
- Always ask before adding a new skill and before removing any skill. Wait for
  an explicit answer.
- Never invent skills, projects, metrics or claims. Claim only what is in
  `original_resume/`, `project_galary/projects.md` or explicitly confirmed by
  the user.
- Use the scripts in this repo: `scripts/compile_latex.py` to compile locally
  and `scripts/ats_check.py` for the mechanical ATS checks.
- Follow `reference/ats-guide.md` on every application.
- `original_resume/`, `project_galary/` and `applications/` are personal data.
  Never commit them or paste their contents into issues, commits or web requests.

## Layout

```
SKILL.md                    the skill / workflow
AGENTS.md                   this file
reference/ats-guide.md      ATS guide and pre-submission checklist
scripts/compile_latex.py    local pdfLaTeX compiler (TinyTeX)
scripts/ats_check.py        mechanical ATS checks
original_resume/            user's original .tex (personal, ignored)
project_galary/projects.md  project pool (personal, ignored)
applications/               per-job output (personal, ignored)
```
