# ResumeTailor

A JD-specific ATS resume flow for a LaTeX resume.

Paste a job description. The agent follows `SKILL.md`: it tailors a copy of your
original `.tex` to the JD, keeps the original's format, structure, fonts,
spacing and content length fixed, picks at most 3 projects from
`project_galary/projects.md`, asks before adding or removing any skill, compiles
locally with pdfLaTeX, and runs the repo's ATS checks.

## Setup

- `original_resume/` — put your original `.tex` resume here. It is the
  immutable master and the final reference for format and length.
- `project_galary/projects.md` — list your projects (link, tech, description,
  bullets, best-for keywords). Obey its accuracy/status note.

Tools:

- Local LaTeX: `python scripts/compile_latex.py --self-test`. If no engine is
  installed: `python scripts/compile_latex.py <file>.tex --install-tinytex`.
- ATS check dependencies: `pip install pypdf pypdfium2 pillow`.

## Use

Paste a JD in the agent chat. Output lands in
`applications/<Company>_<Role>/`:

- `resume_<Company>_<Role>.tex`
- `resume_<Company>_<Role>.pdf`
- `keywords.txt`
- `notes.md`
- `qa/` (optional page images from the ATS check)

## Rules

- `original_resume/` is constant and never edited.
- At most 3 projects per JD, from `project_galary/projects.md` only.
- Ask before adding any skill; ask before removing any skill.
- Never invent skills, projects, metrics or claims.
- `reference/ats-guide.md` is followed on every application.
