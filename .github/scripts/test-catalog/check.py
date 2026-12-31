#!/usr/bin/env python3
# Copyright © Microsoft Corporation
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Check a pull request's readings before they are published.

  check.py --base REF [--head REF] [--repo DIR]

Exits 1 and names each broken rule. It never prints the value that broke one. The files are read from
the commit and not from the checkout, so a link or an uncommitted file cannot stand in for a reading.
Standard library only.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pages  # noqa: E402
import rules  # noqa: E402

READINGS, GENERATED = "doc/tests/", "doc/src/tests/"


class Repo:
    def __init__(self, path):
        self.path = str(path)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.path, *args], check=True, capture_output=True).stdout

    def commit(self, ref):
        return self.git("rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").decode().strip()

    def changed(self, base, head):
        out = self.git("diff", "--name-only", "--no-renames", "-z", f"{base}...{head}")
        return [p.decode("utf-8", "replace") for p in out.split(b"\0") if p]

    def tree(self, commit, where):
        """{path: (mode, size)} of everything below a folder."""
        held = {}
        for line in self.git("ls-tree", "-r", "-l", "-z", "--full-tree", commit, "--", where).split(b"\0"):
            if line:
                facts, _, path = line.partition(b"\t")
                mode, _, _, size = facts.decode().split()
                held[path.decode("utf-8", "replace")] = (mode, int(size) if size.isdigit() else 0)
        return held

    def read(self, commit, path):
        return self.git("cat-file", "blob", f"{commit}:{path}")


def shown(path):
    """A path that cannot start a workflow command or break a line."""
    return re.sub(r"[^A-Za-z0-9_./-]", "?", path)[:120]


def parse(body):
    try:
        doc = json.loads(body.decode("utf-8"))
    except (ValueError, RecursionError):
        return None, ["not JSON"]
    found = rules.problems(doc, publishing=True)
    if not found and rules.layout(doc).encode() != body:
        found = ["the layout is not the one the export writes"]
    return doc, found


def old_reading(repo, base, path):
    try:
        doc = json.loads(repo.read(base, path))
    except (subprocess.CalledProcessError, ValueError, RecursionError):
        return None
    return None if rules.problems(doc) else doc


def day_problems(doc, old, today):
    try:
        date = datetime.date.fromisoformat(doc["reading"]["date"])
    except ValueError:
        return ["reading.date: not a date"]
    # A runner's clock is UTC, so a reading made just after midnight further east is one day ahead.
    if date > today + datetime.timedelta(days=1):
        return ["reading.date: in the future"]
    if old and date.isoformat() < old["reading"]["date"]:
        return ["reading.date: older than the reading it replaces"]
    return []


def verdicts(doc):
    held = {}
    for suite in doc["suites"] if doc else []:
        for cls, test in pages.tests_in(suite):
            if test["repeat"]:
                held[f'{suite["name"]} {cls["name"]}.{test["name"]}'] = test["repeat"]["verdict"]
    return held


def describe(path, old, new):
    """What a reviewer should know changed, as Markdown. Both readings have passed the rules."""
    if not new:
        return [f"### {Path(path).stem}: removed", "", "The page becomes a stub.", ""]
    now, was = pages.tally(new), pages.tally(old) if old else None
    lines = [f'### {new["service"]}: ' + (f'{old["reading"]["date"]} to {new["reading"]["date"]}' if old else f'first reading, {new["reading"]["date"]}'), "",
             f'{new["source_check"]["checked"]} of {len(rules.records(new))} records checked against source by {"an AI agent" if new["source_check"]["by"] == "AI agent" else "a person"}, {new["source_check"]["wrong"]} wrong.', "", "| | Before | After |", "|---|--:|--:|"]
    rows = [(f"{s} tests", sum(now["suites"].get(s, {}).values()), sum(was["suites"].get(s, {}).values()) if was else "") for s in now["suites"]]
    rows += [(v, now["verdicts"].get(v, 0), was["verdicts"].get(v, 0) if was else "") for v in rules.VERDICTS]
    rows += [("contract rows", now["rows"], was["rows"] if was else ""), ("findings", len(new["findings"]), len(old["findings"]) if old else "")]
    lines += [f"| {name} | {before} | {after} |" for name, after, before in rows] + [""]
    a, b = verdicts(old), verdicts(new)
    moved = [f"- `{k}`: {a[k]} to {b[k]}" for k in b if k in a and a[k] != b[k]]
    if moved:
        lines += ["Verdicts that changed:", "", *moved, ""]
    differs = [f"- `{k}`: {', '.join(sorted(v))}" for k, v in rules.mismatches(new).items()]
    if differs:
        lines += ["Called covered, but the two records do not describe the same checks. Compare both tests in source:", "", *differs, ""]
    return lines


def check(repo, base, head, today):
    """(problems, warnings, description) for the readings at `head`, compared with `base`."""
    base, head = repo.commit(base), repo.commit(head)
    changed = repo.changed(base, head)
    touched = [p for p in changed if p.startswith(READINGS) or p == READINGS.rstrip("/")]
    problems, warnings, says = [], [], []

    def bad(path, rule):
        problems.append((shown(path), rule))

    # A MkDocs hook runs code in the build, so the scripts are not the only files that could change a page.
    if touched and len(touched) < len(changed):
        bad(READINGS, "a pull request that changes a reading can change nothing else")
    for path in changed:
        if path.startswith(GENERATED):
            bad(path, "the build writes this folder, so nothing in it is committed")

    good, names = {}, {f"{READINGS}{fork}.json": fork for fork in pages.FORKS}
    held = repo.tree(head, READINGS.rstrip("/"))
    for path, (mode, size) in held.items():
        if path not in names:
            bad(path, "not a fork's reading")
        elif mode != "100644":
            bad(path, "not a plain file")
        elif size > pages.MAX_BYTES:
            bad(path, f"over {pages.MAX_BYTES // 1024 // 1024} MB")
        else:
            doc, found = parse(repo.read(head, path))
            if not found and doc["service"] != names[path]:
                found = ["service: another fork's reading"]
            old = old_reading(repo, base, path) if path in touched else None
            if not found and path in touched:
                found = day_problems(doc, old, today)
            for rule in found:
                # A rule that gets stricter must not block every later pull request on the files already published.
                (problems if path in touched else warnings).append((shown(path), rule))
            if not found:
                good[path] = doc
                if path in touched:
                    says += describe(path, old, doc)
    for path in touched:
        if path in names and path not in held:
            says += describe(path, None, None)

    # A reading can fit every rule and still not draw.
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "in"
        source.mkdir()
        for path, doc in good.items():
            (source / Path(path).name).write_text(rules.layout(doc), encoding="utf-8")
        states = pages.write_pages(source, Path(tmp) / "out", today.isoformat(), lambda name, why: None)
        for path in good:
            if states[names[path]] != "read":
                bad(path, "its page could not be written")
    return problems, warnings, says


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--base", required=True)
    p.add_argument("--head", default="HEAD")
    p.add_argument("--repo", type=Path, default=Path("."))
    args = p.parse_args(argv)
    problems, warnings, says = check(Repo(args.repo), args.base, args.head, datetime.datetime.now(datetime.timezone.utc).date())
    for path, rule in warnings:
        print(f"::warning::{path}: {rule}, so its page becomes a stub")
    for path, rule in problems:
        print(f"::error::{path}: {rule}")
    if problems:
        print(f"Refused: {pages.plural(len(problems), 'problem')}.")
        return 1
    print("\n".join(says or ["No reading changed."]))
    if says and os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("\n".join(says) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
