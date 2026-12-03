#!/usr/bin/env python3
"""Sanity checks for the generated add-on: tag balance, macro references,
image references and map validity. Optionally pass a Wesnoth data/core/macros
directory to verify core macro names too.

Usage: python3 tools/check.py [path/to/wesnoth/data/core/macros]
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import ROOT, TERRAINS  # noqa: E402

errors = []
CORE_IMAGES = ("off-map/", "icons/action/", "terrain/off-map/")
cfgs = glob.glob(os.path.join(ROOT, "**/*.cfg"), recursive=True)

defined = set()
for p in cfgs:
    for line in re.findall(r"^#define (.+)$", open(p, encoding="utf-8").read(), re.M):
        defined |= set(line.split())  # macro name plus its parameter names
core = set()
if len(sys.argv) > 1:
    for p in glob.glob(os.path.join(sys.argv[1], "**/*.cfg"), recursive=True):
        core |= set(re.findall(r"^#define (\S+)", open(p, encoding="utf-8").read(), re.M))

for p in cfgs:
    text = open(p, encoding="utf-8").read()
    rel = os.path.relpath(p, ROOT)
    # strip <<raw>> strings and quoted strings before structural checks
    body = re.sub(r"<<.*?>>", "", text, flags=re.S)
    stack = []
    for n, line in enumerate(body.splitlines(), 1):
        s = line.strip()
        if s.startswith("#"):
            continue
        for m in re.finditer(r"\[(/?)([+]?[a-z_]+)\]", s.split('"')[0] if '"' in s else s):
            close, tag = m.group(1), m.group(2).lstrip("+")
            if close:
                if not stack or stack[-1] != tag:
                    errors.append(f"{rel}:{n}: closing [/{tag}] but open is {stack[-1:]}")
                else:
                    stack.pop()
            else:
                stack.append(tag)
    # macros defined with partial tags are fine as long as each file balances
    if stack:
        errors.append(f"{rel}: unclosed tags {stack}")
    for m in re.finditer(r"\{([A-Z][A-Z0-9_:]+)", body):
        name = m.group(1)
        if name not in defined and core and name not in core:
            errors.append(f"{rel}: unknown macro {name}")
    for m in re.finditer(r'(?:image|halo|icon|image_diagonal)="?([a-z][\w/\-\[\]~]*\.png)', text):
        path = m.group(1)
        expand = re.match(r"(.*)\[(\d+)~(\d+)\](.*)", path)
        paths = [f"{expand.group(1)}{i}{expand.group(4)}" for i in
                 range(int(expand.group(2)), int(expand.group(3)) + 1)] if expand else [path]
        for pp in paths:
            if pp.startswith(CORE_IMAGES):
                continue  # shipped with Wesnoth itself
            if not os.path.exists(os.path.join(ROOT, "images", pp)):
                errors.append(f"{rel}: missing image {pp}")

    for m in re.finditer(r"(sn-[\w-]+\.ogg)", text):
        if not any(os.path.exists(os.path.join(ROOT, d, m.group(1))) for d in ("sounds", "music")):
            errors.append(f"{rel}: missing sound {m.group(1)}")

codes = {t[0] for t in TERRAINS} | {"_off^_usr"}
for p in glob.glob(os.path.join(ROOT, "maps/*.map")):
    rows = [r.split(",") for r in open(p).read().strip().splitlines()]
    widths = {len(r) for r in rows}
    if len(widths) != 1:
        errors.append(f"{p}: ragged rows {widths}")
    starts = 0
    for r in rows:
        for c in r:
            c = c.strip()
            if " " in c:
                starts += 1
                c = c.split(" ")[1]
            if c not in codes:
                errors.append(f"{p}: unknown terrain {c}")
    if starts < 2:
        errors.append(f"{p}: only {starts} starting positions")

print("\n".join(errors) if errors else f"OK: {len(cfgs)} cfg files checked" +
      (f" against {len(core)} core macros" if core else ""))
sys.exit(1 if errors else 0)
