#!/usr/bin/env python3
"""Fails when a C# file under Assets/Scripts is over MAX_FILE lines or a method/constructor is over MAX_FUNC lines.
Warns when one is within WARN_MARGIN of its limit: split it before adding the next feature, not after.
Methods already over the limit are listed in allow.txt with their size: they may shrink but not grow.
Run from anywhere: python3 Tools/SizeCheck/sizecheck.py   (check.sh calls it)."""
import os, re, sys

MAX_FILE, MAX_FUNC, WARN_MARGIN = 3000, 300, 100
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ALLOW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "allow.txt")
KEYWORDS = {"if", "for", "foreach", "while", "switch", "using", "lock", "catch", "return", "new", "fixed", "else",
            "nameof", "typeof", "sizeof", "default", "checked", "unchecked", "when", "await", "throw", "base", "this"}
HEADER = re.compile(r"^\s*(?:\[[^\]]*\]\s*)*(?:[\w<>\[\],.?]+\s+)*?(\w+)\s*(?:<[^()]*>)?\s*\(.*\)\s*"
                    r"(?::\s*(?:base|this)\s*\(.*\))?\s*(?:where\s.*)?\{?\s*$")


def code_only(text):
    """Blanks out comments, strings and chars (keeping newlines) so braces and headers can be read safely."""
    out, i, n = [], 0, len(text)
    while i < n:
        c, nxt = text[i], text[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            while i < n and text[i] != "\n": i += 1
        elif c == "/" and nxt == "*":
            j = text.find("*/", i + 2); j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", text[i:j])); i = j
        elif c == '"' or (c in "@$" and (nxt == '"' or text[i + 1:i + 3] in ('@"', '$"'))):
            verbatim = False
            while text[i] != '"':
                verbatim |= text[i] == "@"; i += 1
            j = i + 1
            while j < n:
                if verbatim and text[j] == '"' and j + 1 < n and text[j + 1] == '"': j += 2; continue
                if not verbatim and text[j] == "\\": j += 2; continue
                if text[j] == '"' or (not verbatim and text[j] == "\n"): break
                j += 1
            out.append('""' + "\n" * text[i:j].count("\n")); i = j + 1
        elif c == "'":
            j = i + 1
            while j < n and text[j] != "'" and text[j] != "\n": j += 2 if text[j] == "\\" else 1
            out.append("''"); i = j + 1
        else:
            out.append(c); i += 1
    return "".join(out)


def functions(lines):
    """(name, first line, line count) for each method/constructor with a block body."""
    for idx, line in enumerate(lines):
        m = HEADER.match(line)
        if not m or m.group(1) in KEYWORDS or "=>" in line or "=" in line.split("(")[0]: continue
        # The body opens on this line or the next non-blank one.
        start = idx
        if not line.rstrip().endswith("{"):
            start = idx + 1
            while start < len(lines) and not lines[start].strip(): start += 1
            if start >= len(lines) or not lines[start].strip().startswith("{"): continue
        depth, j = 0, start
        while j < len(lines):
            depth += lines[j].count("{") - lines[j].count("}")
            if depth <= 0: break
            j += 1
        yield m.group(1), idx + 1, j - idx + 1


def main():
    allow = {}
    if os.path.exists(ALLOW):
        for raw in open(ALLOW, encoding="utf-8"):
            raw = raw.split("#")[0].strip()
            if raw:
                key, size = raw.rsplit(None, 1)
                allow[key] = int(size)
    errors, warnings, seen = [], [], set()
    for dirpath, _, files in os.walk(os.path.join(ROOT, "Assets", "Scripts")):
        for f in sorted(files):
            if not f.endswith(".cs"): continue
            path = os.path.join(dirpath, f)
            rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
            text = open(path, encoding="utf-8-sig", errors="replace").read()
            count = text.count("\n") + (0 if text.endswith("\n") else 1)
            if count > MAX_FILE: errors.append("%s: %d lines (max %d): split it" % (rel, count, MAX_FILE))
            elif count > MAX_FILE - WARN_MARGIN: warnings.append("%s: %d lines, near the %d limit: split before adding more" % (rel, count, MAX_FILE))
            for name, line, size in functions(code_only(text).split("\n")):
                key = "%s:%s" % (rel, name)
                if key in allow:
                    seen.add(key)
                    if size > allow[key]: errors.append("%s:%d %s is %d lines, up from %d (allow.txt): shrink it, don't grow it" % (rel, line, name, size, allow[key]))
                elif size > MAX_FUNC: errors.append("%s:%d %s is %d lines (max %d): split it" % (rel, line, name, size, MAX_FUNC))
                elif size > MAX_FUNC - WARN_MARGIN: warnings.append("%s:%d %s is %d lines, near the %d limit" % (rel, line, name, size, MAX_FUNC))
    for key in sorted(set(allow) - seen): warnings.append("allow.txt: %s no longer found: remove the line" % key)
    for w in warnings: print("size warning: " + w)
    for e in errors: print("SIZE ERROR: " + e)
    if errors: sys.exit(1)
    print("SIZE OK")


if __name__ == "__main__":
    main()
