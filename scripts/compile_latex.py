#!/usr/bin/env python3
"""Portable local LaTeX compiler for the ats-resume-tailor skill.

Compiles a .tex file to PDF with pdfLaTeX (TinyTeX, TeX Live or MacTeX),
auto-installs missing packages with tlmgr when it can, runs the two passes
cross-references need, and reports the page count.

Examples:
  python compile_latex.py resume.tex
  python compile_latex.py resume.tex --pages 1
  python compile_latex.py resume.tex --output-dir build --json
  python compile_latex.py --self-test
  python compile_latex.py resume.tex --install-tinytex   # if no engine found

Exit codes: 0 ok, 1 compile failed, 2 no engine found, 3 page limit exceeded.
"""

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ENGINE = "pdflatex"
TINYTEX_INSTALLER = "https://yihui.org/tinytex/install-bin-unix.sh"


def _home(*parts):
    return os.path.join(os.path.expanduser("~"), *parts)


def _candidate_dirs():
    dirs = [
        _home("Library", "TinyTeX", "bin", "universal-darwin"),
        _home("Library", "TinyTeX", "bin", "x86_64-darwin"),
        _home("Library", "TeX", "texbin"),
        "/Library/TeX/texbin",
        "/opt/homebrew/bin",
        "/usr/local/bin",
        "/usr/bin",
    ]
    for pattern in (
        _home("Library", "TinyTeX", "bin", "*"),
        _home(".TinyTeX", "bin", "*"),
        "/usr/local/texlive/*/bin/*",
        "/opt/texlive/*/bin/*",
    ):
        dirs.extend(sorted(glob.glob(pattern), reverse=True))
    return dirs


def find_tool(name):
    """Find an executable on PATH or in the common TeX install locations."""
    found = shutil.which(name)
    if found:
        return found
    for d in _candidate_dirs():
        p = os.path.join(d, name)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


def missing_engine_message():
    return (
        "No pdflatex found. Install a small TeX distribution first:\n\n"
        f"  curl -sL {TINYTEX_INSTALLER} | sh\n\n"
        "Then reopen the shell (or re-run this script). Alternatively pass\n"
        "  --install-tinytex\n"
        "to install TinyTeX from this script."
    )


def install_tinytex():
    print(f"Installing TinyTeX from {TINYTEX_INSTALLER} ...", file=sys.stderr)
    r = subprocess.run(
        ["sh", "-c", f"curl -sL {TINYTEX_INSTALLER} | sh"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if r.returncode != 0:
        sys.stderr.write(r.stdout + r.stderr)
        return False
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "TinyTeX installed.")
    return True


def run(cmd, cwd):
    return subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


MISSING_RE = [
    re.compile(r"! LaTeX Error: File [`']([^'`]+?\.(?:sty|cls|def|tex))' not found", re.I),
    re.compile(r"! I can't find file [`']([^'`]+?)'", re.I),
    re.compile(r"File [`']([^'`]+?\.(?:sty|cls))' not found", re.I),
]


def missing_files(log):
    found = []
    for rx in MISSING_RE:
        for m in rx.finditer(log):
            name = m.group(1).strip()
            if name and name not in found:
                found.append(name)
    return found


def package_name(filename):
    base = os.path.basename(filename)
    stem, ext = os.path.splitext(base)
    # Font files need their font package, not a .sty of the same name.
    if ext in (".tfm", ".pfb", ".afm", ".otf", ".ttf"):
        return stem.split("-")[0]
    return stem


def install_packages(names, tlmgr):
    installed = []
    for name in names:
        pkg = package_name(name)
        r = run([tlmgr, "install", pkg], cwd=os.getcwd())
        if r.returncode == 0:
            installed.append(pkg)
        else:
            # Some files ship inside a differently named package; try the stem once more.
            r2 = run([tlmgr, "install", name], cwd=os.getcwd())
            if r2.returncode == 0:
                installed.append(name)
    return installed


def compile_once(engine, tex, cwd, outdir, auto_install, tlmgr, max_install_rounds=6):
    """Run one pdflatex pass, installing missing packages and retrying."""
    cmd = [
        engine,
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-file-line-error",
    ]
    if outdir:
        cmd.append(f"-output-directory={outdir}")
    cmd.append(tex)

    last = None
    for _ in range(max_install_rounds + 1):
        last = run(cmd, cwd)
        if last.returncode == 0:
            return last, []
        log = read_log(tex, cwd, outdir)
        missing = missing_files(log)
        if not (missing and auto_install and tlmgr):
            return last, missing
        installed = install_packages(missing, tlmgr)
        if not installed:
            return last, missing
    return last, []


def read_log(tex, cwd, outdir):
    stem = os.path.splitext(os.path.basename(tex))[0]
    log_path = os.path.join(outdir or cwd, stem + ".log")
    try:
        with open(log_path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def page_count(log):
    m = re.search(r"Output written on .*?\((\d+) pages?", log, re.S)
    if m:
        return int(m.group(1))
    m = re.search(r"\((\d+) pages?", log)
    return int(m.group(1)) if m else None


def find_pdf(tex, cwd, outdir):
    stem = os.path.splitext(os.path.basename(tex))[0]
    candidate = os.path.join(outdir or cwd, stem + ".pdf")
    return candidate if os.path.isfile(candidate) else None


def error_excerpt(log):
    lines = log.splitlines()
    hits = [i for i, l in enumerate(lines) if l.startswith("!") or re.match(r".*:\d+: ", l)]
    if not hits:
        return "\n".join(lines[-25:])
    start = max(0, hits[0] - 2)
    return "\n".join(lines[start : hits[0] + 12])


def self_test():
    engine = find_tool(ENGINE)
    if not engine:
        print("FAIL self-test: " + missing_engine_message().splitlines()[0])
        return 2
    tmp = tempfile.mkdtemp(prefix="latex-selftest-")
    tex = os.path.join(tmp, "self.tex")
    with open(tex, "w", encoding="utf-8") as fh:
        fh.write(
            "\\documentclass{article}\n"
            "\\begin{document}\n"
            "ATS resume compiler self-test.\\par\n"
            "Page two.\\newpage\n"
            "Second page.\n"
            "\\end{document}\n"
        )
    rc, info = build(tex, output_dir=None, auto_install=True, pages=None)
    if rc == 0 and info["pages"] == 2 and os.path.isfile(info["pdf"]):
        print(f"ok    self-test ({info['pdf']}, {info['pages']} pages)")
        return 0
    print(f"FAIL self-test: {info}")
    return 1


def build(tex, output_dir=None, auto_install=True, pages=None):
    engine = find_tool(ENGINE)
    if not engine:
        return 2, {"error": missing_engine_message()}

    tex = os.path.abspath(tex)
    if not os.path.isfile(tex):
        return 1, {"error": f"not found: {tex}"}
    cwd = os.path.dirname(tex)
    texname = os.path.basename(tex)

    outdir = None
    if output_dir:
        outdir = os.path.abspath(output_dir)
        os.makedirs(outdir, exist_ok=True)

    tlmgr = find_tool("tlmgr") if auto_install else None

    # Two passes: the first settles references, the second writes the final PDF.
    for _ in range(2):
        result, missing = compile_once(engine, texname, cwd, outdir, auto_install, tlmgr)
        if result.returncode != 0:
            log = read_log(texname, cwd, outdir)
            return 1, {
                "error": error_excerpt(log) or (result.stdout + result.stderr).strip()[-1500:],
                "missing": missing,
                "engine": engine,
            }

    log = read_log(texname, cwd, outdir)
    pdf = find_pdf(texname, cwd, outdir)
    n = page_count(log)

    if pdf is None:
        return 1, {"error": "pdflatex reported success but no PDF was written", "log": log[-1500:]}
    if pages is not None and n is not None and n > pages:
        return 3, {
            "error": f"{n} pages exceeds the {pages}-page limit",
            "pdf": pdf,
            "pages": n,
        }
    return 0, {"pdf": pdf, "pages": n, "engine": engine, "log": os.path.join(outdir or cwd, os.path.splitext(texname)[0] + ".log")}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compile a .tex resume to PDF with local pdfLaTeX.")
    ap.add_argument("tex", nargs="?", help="the .tex file to compile")
    ap.add_argument("--output-dir", help="write the PDF, .aux and .log here instead of next to the .tex")
    ap.add_argument("--pages", type=int, help="fail if the PDF has more than this many pages")
    ap.add_argument("--no-install", action="store_true", help="never run tlmgr to install missing packages")
    ap.add_argument("--install-tinytex", action="store_true", help="install TinyTeX if no pdflatex is found")
    ap.add_argument("--self-test", action="store_true", help="compile a tiny sample document to check the setup")
    ap.add_argument("--json", action="store_true", help="print a machine-readable result")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    if not args.tex:
        ap.error("a .tex file is required (or pass --self-test)")

    if not find_tool(ENGINE) and args.install_tinytex:
        if not install_tinytex():
            print("TinyTeX installation failed.", file=sys.stderr)
            return 2

    rc, info = build(
        args.tex,
        output_dir=args.output_dir,
        auto_install=not args.no_install,
        pages=args.pages,
    )

    if args.json:
        print(json.dumps({"ok": rc == 0, "exit": rc, **info}, ensure_ascii=False))
        return rc

    if rc == 0:
        pages = f"{info['pages']} pages" if info.get("pages") is not None else "page count unknown"
        print(f"OK    {info['pdf']} ({pages})")
    else:
        print(f"FAIL  {info.get('error', 'unknown error')}", file=sys.stderr)
        if info.get("missing"):
            print("Missing files: " + ", ".join(info["missing"]), file=sys.stderr)
        if rc == 2:
            print("\n" + missing_engine_message(), file=sys.stderr)
    return rc


if __name__ == "__main__":
    sys.exit(main())
