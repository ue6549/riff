#!/usr/bin/python3
"""Verify every pointer in INDEX.md against a knowledge root:
- each `KEY §sec · a–b` starts at that section's heading and ends where the section ends;
- each ID listed in parentheses after a pointer has its row inside that line range;
- every other cited ID has a row in the snapshot, and IDs listed as REFUTED/RETRACTED really are;
- no ID has more than one defining row (a row in a table whose first column is `ID`) in its home document. Letter suffixes (`KB-053b`, `RV-03a`) are distinct IDs.

  check_kb_index.py INDEX.md KNOWLEDGE_ROOT
"""
import re
import sys

index_path, root = sys.argv[1], sys.argv[2]
text = open(index_path).read()
files = dict(re.findall(r"^\| ([A-Z]+) \| `([^`]+)` \|", text, re.M))
docs = {k: open("%s/%s" % (root, f)).read().split("\n") for k, f in files.items()}
ID = r"\b(?:KB-R?\d{2,3}[a-z]?|CF-\d{3}|COQ-\d{2}|RV-\d{2}[a-z]?|SC-\d{2}|NC-\d{2})\b"
HOME = {"KB": "E", "CF": "F", "COQ": "G", "RV": "G", "SC": "G", "NC": "NCA"}
errors, ptrs, scoped = [], 0, 0


def row_line(i):
    lines = docs[HOME[i.split("-")[0]]]
    pat = re.compile(r"^\| \*{0,2}%s\*{0,2} \|" % re.escape(i))
    return next((n + 1 for n, l in enumerate(lines) if pat.match(l)), None)


for key, sec, a, b, ids in re.findall(r"\b([A-Z]+) (?:§([\w.]+)|\"[^\"]+\") · (\d+)–(\d+)(?: \(([^)]*)\))?", text):
    ptrs += 1
    if key not in docs:
        errors.append("unknown document key %s" % key)
        continue
    lines, a, b = docs[key], int(a), int(b)
    head = re.match(r"(#+) (.*)", lines[a - 1])
    if not head:
        errors.append("%s %s: line %d is not a heading" % (key, sec, a))
        continue
    if sec and not re.match(r"%s\b" % re.escape(sec), head.group(2)):
        errors.append("%s §%s: line %d heading is %r" % (key, sec, a, head.group(2)[:50]))
    level, end = len(head.group(1)), len(lines)
    for i in range(a, len(lines)):
        h = re.match(r"(#+) ", lines[i])
        if h and len(h.group(1)) <= level:
            end = i
            break
    while end > a and not lines[end - 1].strip():
        end -= 1
    if b != end and b != end + 1:
        errors.append("%s §%s: ends at %d, section ends at %d" % (key, sec, b, end))
    for i in re.findall(ID, ids):
        scoped += 1
        n = row_line(i)
        if n is None or not a <= n <= b:
            errors.append("%s is not in %s §%s · %d–%d (row at %s)" % (i, key, sec, a, b, n))

for i in sorted(set(re.findall(ID, text))):
    if row_line(i) is None:
        errors.append("ID %s has no row in the snapshot" % i)
for key in sorted(set(HOME.values()) & set(docs)):
    seen, header = {}, None
    lines = docs[key]
    for n, l in enumerate(lines):
        if n + 1 < len(lines) and lines[n + 1].startswith("|---"):
            header = l.split("|")[1].strip()
        m = re.match(r"^\| \*{0,2}(%s)\*{0,2} \|" % ID, l)
        if m and header == "ID":
            seen.setdefault(m.group(1), []).append(n + 1)
    errors += ["%s is defined %d times in %s (lines %s)" % (i, len(ns), key, ns) for i, ns in seen.items() if len(ns) > 1]
for line in text.split("\n"):
    for i, status in re.findall(r"`(%s)` (REFUTED|RETRACTED)" % ID, line):
        n = row_line(i)
        if n and status not in docs[HOME[i.split("-")[0]]][n - 1]:
            errors.append("%s is listed as %s but its row does not say so" % (i, status))

words = len(text.split())
print("pointers %d, scoped IDs %d, files %d, words %d (~%d tokens)" % (ptrs, scoped, len(files), words, words * 4 // 3))
print("\n".join(errors) or "OK")
sys.exit(1 if errors else 0)
