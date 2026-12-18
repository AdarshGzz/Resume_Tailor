---
name: ats-resume-tailor
description: >
  Tailor a LaTeX resume for one pasted job description. Uses the immutable
  original .tex in original_resume/ as the fixed template and the projects in
  project_galary/projects.md as the only project pool (max 3 per JD). Keeps
  format, structure, fonts, font sizes, font style, spacing, section gaps and
  content length exactly as the original. Asks before adding or removing any
  skill. Compiles locally with pdfLaTeX and checks with the repo's ATS script.
  Use when the user pastes a JD and wants a JD-specific ATS resume.
---

# ATS Resume Tailoring — JD-specific LaTeX resume

Given a pasted job description (JD), produce a tailored resume from the fixed
`original_resume/` master, choosing up to 3 projects from
`project_galary/projects.md`, and compile it to a text-based PDF locally.
The result must beat other candidates on relevance and ATS parsing **without a
single invented fact**.

## Repo layout (the whole flow)

- `original_resume/` — the **one** original `.tex` resume. It is the constant,
  immutable master and the final reference for format, structure, fonts, font
  size, font style, spacing, section gaps and content length. **Never edit,
  overwrite or move it.**
- `project_galary/projects.md` — the closed project pool. Pick at most **3**
  projects per JD. Obey any accuracy/status note in the file.
- `applications/<Company>_<Role>/` — output folder: tailored `.tex`, compiled
  `.pdf`, `keywords.txt`, `notes.md`, and optional `qa/` page images.
- `scripts/compile_latex.py` — local pdfLaTeX compiler (auto-detects TinyTeX /
  TeX Live / MacTeX, two passes, installs missing packages via `tlmgr`).
- `scripts/ats_check.py` — the repo's mechanical ATS checks (page count,
  text-based PDF, keyword coverage, layout/render warnings).
- `reference/ats-guide.md` — the ATS guide this skill follows on every JD.

If `original_resume/` has no `.tex` or more than one, ask which file is the
master. If `project_galary/projects.md` is missing or empty, ask the user to add
projects before building anything.

## Pipeline

```
FIT CHECK → JD KEYWORDS → KEYWORD MAP → APPROVAL GATE (add/remove skills)
→ PROJECT SELECTION (≤3 from project_galary/projects.md)
→ TARGETED TEXT EDITS → LOCAL COMPILE → ATS CHECK → OUTPUT
```

## Steps

1. **Read the original `.tex`.** Record its sections, section order, bullet
   count per section, project slots and compiled page count. Run
   `python scripts/compile_latex.py original_resume/<file>.tex --json` once to
   get the original page count (do not write build files into
   `original_resume/`; use `--output-dir /tmp/orig-build`).
2. **Fit check first.** Read the JD and flag hard blockers before building:
   work authorisation/location limits, required languages, seniority mismatch,
   mandatory domain experience or certifications, duplicate application in
   `applications/`. Give a one-line rating: strong, good, moderate or long shot.
   If there is a hard blocker, say so and ask whether to continue.
3. **Extract and rank JD keywords** per `reference/ats-guide.md` section 4:
   Tier 1 (exact title, must-haves, anything repeated 2+ times), Tier 2
   (responsibilities/preferred), Tier 3 (mentioned once). Use the JD's exact
   spelling and acronym style. Ignore benefits, EEO text and marketing fluff.
4. **Map every keyword to evidence** in the original resume or the project
   gallery (see "Keyword categories"). Any keyword with no evidence is a gap and
   is not added.
5. **Approval gate — add and remove.** For every skill you would ADD that is
   not in the original, and every skill you would REMOVE that is in the
   original, stop and ask the user first (see "Skills need explicit approval").
   Wait for the answer. Never proceed on silence.
6. **Select projects (≤3)** from `project_galary/projects.md` that best match
   the JD's Tier 1 and Tier 2 keywords (see "Projects").
7. **Make minimal targeted text edits** (see "Editing rules") keeping the
   original's preamble, commands, structure, fonts, spacing and content length.
8. **Compile locally:**
   `python scripts/compile_latex.py applications/<Company>_<Role>/resume_<Company>_<Role>.tex --pages <original-page-count>`
   Fix any compile error by touching only the affected text, never the template.
9. **Write `keywords.txt`** in the application folder: one supported JD keyword
   per line, only keywords that actually appear in the tailored PDF. Aim for
   25–35; fewer is fine if that is all the candidate honestly supports.
10. **Run the repo ATS check:**
    `python scripts/ats_check.py applications/<Company>_<Role>/resume_<Company>_<Role>.pdf --keywords applications/<Company>_<Role>/keywords.txt --pages <original-page-count> --render applications/<Company>_<Role>/qa`
    Fix every `FAIL` and re-run. Open the page images when you can and check for
    cut-off text, a stranded heading and awkward gaps; fix by rewording only.
    If a check is skipped for a missing dependency, say so in the reply.
11. **Write `notes.md`** and **report briefly** (see "Output behavior").

## Format is final (non-negotiable)

The original resume defines the entire look. Copy it; never redesign it. All of
these are fixed:

- `\documentclass`, packages, geometry/margins, page size.
- Font family, font size, font style, colors, line spacing.
- Section order, section/subsection formatting, spacing and gaps between sections.
- Bullet environments (`\resumeItem`, etc.), `\resumeSubheading`, `\projtitle`,
  `\href`, icons, header/footer.
- Custom commands/environments, tabular/column structures.
- **Content length:** same number of sections, bullets and project slots (max 3
  projects), and the same approximate line budget per bullet. Do not add or
  remove sections or bullets.

Only the **text inside** sections changes. Never convert a bullet to a
paragraph, never swap the template, never rebuild from scratch.

## Skills need explicit approval (hard gate)

The original resume is the baseline; never change its skill set silently.

- **Adding:** before putting any skill, tool, technology, framework,
  certification or metric on the resume that is not already in the original,
  list it with the exact JD line asking for it, say the original does not
  support it, ask a direct yes/no, and **wait**. Only an explicit "yes" allows
  it. Record the item only in Skills/Summary unless the user confirms employer
  evidence — never invent a bullet.
- **Removing:** before removing any skill that is in the original, name it, say
  why (e.g. irrelevant to this JD), ask a direct yes/no, and **wait**.
- A "yes" applies only to this one application. Silence or no answer means
  leave the resume as it is and record the item as a gap.
- Never change `original_resume/`; approval affects the tailored copy only,
  unless the user separately says to update the master.

## Projects (max 3, from the gallery only)

- Read `project_galary/projects.md`; treat it as the complete, closed list.
- Choose at most 3 projects that best match the JD's Tier 1 and Tier 2
  keywords, and never more than the number of project slots in the original.
- Use only the project's real name, link, tech and description from the file.
  Never invent a project, link, metric or technology.
- **Obey the gallery's accuracy/status note.** Entries marked concept, proposed
  or plan are NOT completed projects: never write them as built, shipped or
  launched. Prefer confirmed projects. If a concept is the best match, ask the
  user whether it is built before using it; if not, leave it out.
- If a project's link is blank, omit the `\href` arrow on the title line but
  keep the `$|$ Tech` part.
- Keep the original project section's layout and space; only the chosen
  projects' text changes.

## Source-of-truth priority

1. **Original resume** (`original_resume/`) — employment history, titles,
   companies, dates, existing projects, achievements, metrics, education, links,
   and every formatting rule.
2. **Project gallery** (`project_galary/projects.md`) — the only extra projects
   allowed.
3. **Job Description** — target keywords, terminology, emphasis.
4. **Explicit user input** — only what the user confirms in this conversation.

## No-fabrication rule (absolute)

Never add technologies, frameworks, metrics, jobs, projects, certifications,
years or expertise not supported by the original resume, the project gallery, or
explicit user input. Related ≠ equivalent: PostgreSQL does NOT justify
"AWS RDS"; Express does NOT justify NestJS. If a JD keyword has no evidence,
exclude it and report it as a gap.

## Keyword categories

- **A — Exact match:** already in the original → prioritize; use the JD's
  canonical spelling.
- **B — Supported conceptual match:** existing work can be truthfully expressed
  in JD terminology ("Built REST APIs using Express" → "Built scalable REST APIs
  using Express"). OK; do not overstate.
- **C — Related but unsupported:** do NOT add; ask via the approval gate.
- **D — Unsupported:** NEVER add without explicit approval.

Synonyms may be normalized to JD terminology when the underlying work is
identical (REST API ≈ RESTful API).

## Editing rules

- Edit existing bullets; do not add new bullets, sections or jobs.
- Preserve content length: same bullet count, same approximate line count per
  bullet. Reword; do not expand.
- The original page count is a HARD constraint. Solve overflow by tightening
  wording, never by shrinking fonts, margins or spacing.
- Minimal edit principle: leave bullets that already match well untouched.
  Ideal result is 80–90% original text.
- Preserve all existing metrics verbatim; never invent metrics.
- Never change company names, official job titles or dates.
- Skills section: keep the categories and structure; reorder within categories
  so JD-relevant supported skills come first. Never drop a skill without
  approval; no duplicates.
- Headline/summary: tailor to the JD identity and strongest supported stack;
  evidence-driven, never "passionate engineer seeking opportunities".
- Strong verbs (Built, Designed, Architected, Optimized, Automated…); avoid
  AI-clichés (leveraged, spearheaded, cutting-edge, results-driven); avoid
  repeating the same keyword; keep information density high.
- High-value placement order: Experience bullets & Projects & Skills > Summary.
- No hidden text, white text, keyword stuffing or fake keyword lists.
- Follow `reference/ats-guide.md` on every application (exact JD wording,
  single-column/parseable text, consistent date format, no icons).

## LaTeX safety

Preserve all commands; escape literal `& % $ # _ { }` correctly; keep braces and
environments balanced; never break hyperlinks. Fix compilation errors by editing
only the affected text — never by redesigning.

## Local compilation (pdfLaTeX / TinyTeX)

```bash
python scripts/compile_latex.py applications/<Company>_<Role>/resume_<Company>_<Role>.tex --pages <original-page-count>
```

- Finds `pdflatex` in TinyTeX / TeX Live / MacTeX locations, runs the two passes
  cross-references need, auto-installs missing packages via `tlmgr`, reports the
  page count and fails if it exceeds `--pages`.
- `--json` prints a machine-readable result; `--output-dir DIR` keeps `.aux` /
  `.log` / `.pdf` elsewhere.
- If no engine is found: `python scripts/compile_latex.py --self-test` to
  diagnose, or `python scripts/compile_latex.py <file>.tex --install-tinytex`
  to install TinyTeX once.

## ATS check (repo script)

```bash
python scripts/ats_check.py applications/<Company>_<Role>/resume_<Company>_<Role>.pdf \
  --keywords applications/<Company>_<Role>/keywords.txt \
  --pages <original-page-count> \
  --render applications/<Company>_<Role>/qa
```

- Fails on: more pages than allowed, non-text PDF, or any keyword in
  `keywords.txt` missing from the PDF text.
- Warns on: keyword count outside 25–35, one-word line, nearly empty last page.
- `--render` needs `pypdfium2` and `pillow`; keyword/text checks need `pypdf`.
- Fix failures by rewording/tightening, never by changing format.

## Validation checklist before output

Fit verdict stated · nothing fabricated · every add/remove approved · template,
section order, fonts and spacing identical · same page count, bullet count and
content length · ≤3 projects, all from `project_galary/projects.md`, status note
respected · Tier 1+2 supported keywords included with exact JD spelling and no
stuffing · natural readable bullets the candidate can defend at interview ·
LaTeX balanced and compiles · `ats_check.py` passes with no `FAIL`.

## Output behavior

1. Save in `applications/<Company>_<Role>/`:
   - `resume_<Company>_<Role>.tex`
   - `resume_<Company>_<Role>.pdf` (compiled locally)
   - `keywords.txt`
   - `notes.md`: fit verdict and blockers; exact title used; keywords matched;
     projects chosen and why; every skill added/removed and the user's decision;
     edits made and why; gaps; full JD text.
2. Report briefly: target role · fit verdict · supported JD keywords included ·
   projects chosen (and why) · skills added/removed and the decision · gaps
   intentionally excluded · format/length preserved (yes/no) · compile status
   and page count · ATS check result.

## Golden rule

Priority order: Truthfulness → Relevant Experience → JD Alignment → ATS
Compatibility → Human Readability → Format/Length Preservation → Local Compile →
ATS Check. All must hold. The output must remain recognizably the same resume,
with the same format and length, and only the emphasis changed.
