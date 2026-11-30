#!/usr/bin/env python3
"""Check that a batch changed only comments.

Compares the version at git HEAD with the working tree after stripping comments
from both sides. If the remaining code differs, the batch mixed logic into a
comment-only change and this script exits 1.

Cross-platform, standard library only:

    python comment_only_check.py                 # files changed vs HEAD
    python comment_only_check.py src/a.ts src/b.py
    python comment_only_check.py --base origin/main

Limits: string/template parsing is heuristic. Python files use tokenize; when
tokenize fails the generic scanner is used. Docstrings are strings, not
comments, so changing one is reported as a change (correct: docstrings are
runtime objects).
"""

import argparse
import io
import os
import re
import subprocess
import sys
import tokenize

C_LIKE = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rs", ".java",
          ".kt", ".kts", ".cs", ".c", ".h", ".cc", ".cpp", ".hpp", ".swift",
          ".scala", ".dart", ".php", ".css", ".scss", ".less", ".vue", ".svelte"}
HASH_COMMENT = {".py", ".rb", ".sh", ".bash", ".zsh", ".yml", ".yaml", ".toml",
                ".ini", ".cfg", ".conf", ".ps1", ".r", ".pl", ".mk"}
SKIP_EXT = {".md", ".markdown", ".txt", ".json", ".lock", ".png", ".jpg",
            ".jpeg", ".gif", ".svg", ".ico", ".pdf", ".zip", ".woff", ".woff2",
            ".ttf", ".map", ".min.js", ".min.css"}


def run(args):
    return subprocess.run(args, capture_output=True, check=False)


def changed_files(base):
    out = run(["git", "diff", "--name-only", base]).stdout.decode("utf-8", "replace")
    names = [n for n in out.splitlines() if n.strip()]
    status = run(["git", "status", "--porcelain"]).stdout.decode("utf-8", "replace")
    for line in status.splitlines():
        path = line[3:].strip()
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        if path and path not in names:
            names.append(path)
    return names


def strip_python(text):
    lines = text.splitlines()
    try:
        drop = {tok.start[0]
                for tok in tokenize.generate_tokens(io.StringIO(text).readline)
                if tok.type == tokenize.COMMENT}
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return strip_generic(text, hash_comment=True)
    return "\n".join(l.rstrip() for i, l in enumerate(lines, 1) if i not in drop)


def strip_generic(text, hash_comment=False):
    out = []
    for line in text.splitlines():
        out.append(_strip_line(line, hash_comment).rstrip())
    return "\n".join(out)


def _strip_line(line, hash_comment):
    i, n = 0, len(line)
    quote = None
    while i < n:
        ch = line[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in "'\"`":
            quote = ch
            i += 1
            continue
        if line.startswith("//", i):
            return line[:i]
        if line.startswith("/*", i):
            end = line.find("*/", i + 2)
            if end == -1:
                return line[:i]
            line = line[:i] + " " + line[end + 2:]
            n = len(line)
            continue
        if hash_comment and ch == "#":
            prev = line[i - 1] if i else " "
            if prev.isspace():
                return line[:i]
        i += 1
    return line


def strip_comments(path, text):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".py":
        return strip_python(text)
    if ext in C_LIKE:
        return strip_generic(text)
    if ext in HASH_COMMENT:
        return strip_generic(text, hash_comment=True)
    return text


def read_head(path, base):
    res = run(["git", "show", "%s:%s" % (base, path)])
    if res.returncode != 0:
        return None
    return res.stdout.decode("utf-8", "replace")


def read_worktree(path):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8", "replace")
    except OSError:
        return None


def normalize(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*", help="files to check; default: changed vs base")
    ap.add_argument("--base", default="HEAD", help="git revision to compare with (default HEAD)")
    args = ap.parse_args()

    files = args.files or changed_files(args.base)
    if not files:
        print("no changed files")
        return 0

    bad = []
    for path in files:
        ext = os.path.splitext(path)[1].lower()
        if ext in SKIP_EXT or path.endswith(".min.js"):
            print("SKIP          %s" % path)
            continue
        head = read_head(path, args.base)
        work = read_worktree(path)
        if work is None:
            print("DELETED       %s" % path)
            continue
        if head is None:
            print("NEW FILE      %s" % path)
            bad.append(path)
            continue
        if normalize(strip_comments(path, head)) == normalize(strip_comments(path, work)):
            print("COMMENT-ONLY  %s" % path)
        else:
            print("CODE CHANGED  %s" % path)
            bad.append(path)

    if bad:
        print("\n%d file(s) changed beyond comments: %s" % (len(bad), ", ".join(bad)))
        return 1
    print("\nall %d file(s) comment-only" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
