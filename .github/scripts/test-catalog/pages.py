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

"""Write the Tests pages of the docs site from the readings in doc/tests/.

  pages.py READINGS OUT [--date YYYY-MM-DD]

Writes an overview and one page for each fork, 15 files in all, and always exits 0 once they are
written. A fork whose reading is missing or refused gets a dated stub, and the reason is a warning.
Standard library only.
"""

import argparse
import datetime
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules  # noqa: E402

FORKS = (
    "dataset", "entitlements", "file", "indexer", "indexer-queue", "legal", "notification",
    "partition", "register", "schema", "search", "secret", "storage", "workflow",
)
PRIVATE_REPOS = {"dataset", "notification", "register", "secret"}
REFERENCE = "acceptance"
VERDICTS = (("covered", "cov", "Covered"), ("covered but for content type", "cty", "Covered but for content type"),
            ("sends nothing", "nil", "Sends nothing"), ("keep", "kp", "Keep"))
GRADES = {0: "proves nothing", 1: "status only", 2: "body or headers", 3: "state read back", None: "unread"}
MARKS = {"same": "the same test in both suites", "part": "a matching test, with a difference", "only": "no match"}
GROUPS = (
    ("nothing lost", "Nothing is lost", "Every test repeats an acceptance test or sends no request."),
    ("content type lost", "Only a content-type check is lost", "The same, except that a test also checks the response's content type."),
    ("keep", "Keep", "At least one test checks something no acceptance test does."),
)
LOST = {
    "nothing": "Nothing.", "content type": "The check of the response's content type.", "sends no request": "Nothing. It sends no request.",
    "class unread": "Unknown. The class could not be read.", "no match": "Everything. No acceptance test sends this request.",
    "different input": "The acceptance test sends different input.", "partition header": "The two tests differ on the data-partition-id header.", "own checks": "Checks made only here: ", "reads differ": "A check that one reading found only here.",
}
RUNS = {"excluded": "The descriptor leaves it out.", "disabled": "It is disabled in source.", "setting off": "A setting turns it off.", "empty": "Its body is empty."}
MAX_BYTES = 8 * 1024 * 1024


def e(value):
    """Text as HTML. The characters Markdown acts on are written as entities too."""
    return re.sub(r"[&<>\"'`\[\]{}*~|\\!#:@=]", lambda m: f"&#{ord(m.group())};", str(value))


def words(name):
    """A class name that may break only between its words."""
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "<wbr>", e(name))


def plural(n, noun):
    return f"{n} {noun}" if n == 1 else f"{n} {noun}{'es' if noun.endswith('s') else 's'}"


def day(text):
    d = datetime.date.fromisoformat(text)
    return f"{d.day} {d:%b %Y}"


def secs(value):
    return "under 1" if value < 1 else f"{value:,.0f}"


def num(key, value):
    """A visible count, marked so that a test can compare it with the tool's page."""
    return f'<b data-n="{e(key)}">{value}</b>'


# --- what a reading adds up to ----------------------------------------------


def tests_in(suite):
    return [(c, t) for c in suite["classes"] for t in c["tests"]]


def tally(doc):
    """Every count the pages show, by the tool's own rules."""
    names = [s["name"] for s in doc["suites"]]
    out = {"suites": {}, "verdicts": Counter(), "groups": {}, "split": Counter(), "rows": len(doc["rows"]), "category": {}, "hollow": {}}
    out["documented"] = sum(r["documented"] for r in doc["rows"])
    proving, nothing = {n: set() for n in names}, {n: set() for n in names}
    for row in doc["rows"]:
        for name, cell in row["suites"].items():
            if cell["grade"] is not None:
                (proving if cell["grade"] else nothing)[name].update(cell["tests"])
        held = {n: (row["suites"].get(n) or {}).get("grade") or 0 for n in names}
        best = max(held.values(), default=0)
        leaders = [n for n in names if held[n] == best]
        if best:
            kind = leaders[0] if len(leaders) == 1 else "equal"
        else:
            kind = "unread" if any(c["grade"] is None for c in row["suites"].values()) else "untested"
        out["category"][row["id"]] = kind
        out["split"][kind] += 1
    for suite in doc["suites"]:
        name, held = suite["name"], tests_in(suite)
        out["suites"][name] = Counter(t["status"] for _, t in held)
        out["hollow"][name] = sum(
            t["status"] == "empty"
            or t["status"] == "passed" and ((t["record"] or {}).get("runs", "yes") != "yes" or f"{c['name']}.{t['name']}" in nothing[name] - proving[name])
            for c, t in held
        )
        if name == REFERENCE:
            continue
        for cls in suite["classes"]:
            # A test run once for each case has one verdict.
            verdicts = {t["name"]: t["repeat"]["verdict"] for t in cls["tests"] if t["repeat"]}
            out["verdicts"].update(verdicts.values())
            if cls["group"]:
                group = out["groups"].setdefault(cls["group"], {"classes": 0, "tests": 0, "seconds": 0.0})
                group["classes"] += 1
                group["tests"] += len(verdicts)
                group["seconds"] += cls["seconds"]
    return out


# --- pieces -----------------------------------------------------------------


def key():
    return '<p class="tc-key">' + "".join(f'<span><i class="{c}"></i>{e(v)}</span>' for v, c, _ in VERDICTS) + "</p>"


def bar(name, counts, top):
    said = ", ".join(f"{counts.get(v, 0)} {v}" for v, _, _ in VERDICTS)
    parts = "".join(f'<i class="{c}" style="width:{100 * counts[v] / top:.2f}%" title="{counts[v]} {e(v)}"></i>' for v, c, _ in VERDICTS if counts.get(v))
    return f'<div class="tc-bar" role="img" aria-label="{e(name)}&#58; {e(said)}">{parts}</div>'


def checks_of(record):
    whats = [c["what"] for c in record["checks"]]
    headers = [w for w in whats if w.startswith("header ")]
    if len(headers) > 3:
        whats = [w for w in whats if w not in headers] + [f"{len(headers)} headers"]
    return ", ".join(whats) or "nothing"


def under_test(record):
    return [c for c in record["calls"] if c["role"] == "under test"]


def call_line(call):
    names = list(call["query"])
    parts = [f'<code>{e(call["verb"])} {e(call["path"])}{" ?" + e(", ".join(names)) if names else ""}</code>']
    parts[0] += (" &rarr; " + (" or ".join(map(str, call["status"])) if call["status"] else "status not checked"))
    if call["body"]:
        parts.append("body&#58; " + e(", ".join(call["body"])))
    odd = [f"{h['name']} {h['sent']}" for h in call["headers"] if h["sent"] != "set"] + [h["name"] for h in call["headers"] if h["sent"] == "set"]
    if call["partition"] in ("blank", "none") and not any(h["name"].lower() == "data-partition-id" for h in call["headers"]):
        odd.append("data-partition-id " + {"blank": "blank", "none": "not sent"}[call["partition"]])
    if odd:
        parts.append("headers&#58; " + e(", ".join(odd)))
    role = "" if call["role"] == "under test" else f'<span class="tc-role">{e(call["role"])}</span> '
    return f'<li class="{"ut" if call["role"] == "under test" else "side"}">{role}{" &middot; ".join(parts)}</li>'


def checks_cell(record):
    """Every check, grouped by what it compares the response with."""
    held = {}
    for check in record["checks"]:
        held.setdefault(check["against"], []).append(check["what"])
    return "<br>".join(f'{e(", ".join(whats))} <span class="tc-dim">against {e(against)}</span>' for against, whats in held.items()) or "nothing"


def facts_of(record):
    """The four facts a record gives, as table cells."""
    callers = list(dict.fromkeys(c["caller"] for c in under_test(record) or record["calls"]))
    return {
        "Sentence": e(record["intent"]),
        "Caller": e(", ".join(callers) or "none"),
        "Calls": f'<ol>{"".join(map(call_line, record["calls"]))}</ol>' if record["calls"] else e(RUNS.get(record["runs"], "No request.")),
        "Checks": checks_cell(record),
    }


def test_block(suite, cls, test, partner, repeated_by):
    record, repeat = test["record"], test["repeat"]
    chip = ""
    if repeat:
        style = next(c for v, c, _ in VERDICTS if v == repeat["verdict"])
        chip = f'<span class="tc-chip"><i class="{style}"></i>{e(repeat["verdict"])}</span>'
    elif test["status"] != "passed":
        chip = f'<span class="tc-chip">{e(test["status"])}</span>'
    case = f" case {test['case']}" if test["case"] is not None else ""
    title = e(record["intent"]) if record else {"failed": "Failed. Only its status is published.", "error": "Ended in an error. Only its status is published."}.get(test["status"], "Not read.")
    head = f'<summary><span class="tc-t">{title}</span>{chip}<span class="tc-id">{e(test["name"])}{e(case)}</span></summary>'
    if not record:
        return f'<details class="tc-test">{head}</details>'
    mine = facts_of(record)
    if partner and partner[1]["record"]:
        theirs = facts_of(partner[1]["record"])
        rows = f'<tr><th></th><th>{e(suite)}</th><th>{REFERENCE}</th></tr><tr><th>Test</th><td>{e(cls["name"])}<br>{e(test["name"])}</td><td>{e(partner[0]["name"])}<br>{e(partner[1]["name"])}</td></tr>'
        rows += "".join(f"<tr><th>{k}</th><td>{mine[k]}</td><td>{theirs[k]}</td></tr>" for k in mine)
    else:
        rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in mine.items() if k != "Sentence")
    notes = []
    if repeat:
        notes.append(f'<b>What is lost without it&#58;</b> {e(LOST[repeat["reason"]])}{e(", ".join(repeat["only_here"])) if repeat["reason"] == "own checks" else ""}')
    if repeat and repeat["verdict"].startswith("covered") and partner and partner[1]["record"]:
        extra = rules.checks_beyond(record, partner[1]["record"]) - ({"content type"} if repeat["verdict"] != "covered" else set())
        if extra:
            notes.append(f'<b>Named differently in the two records&#58;</b> {e(", ".join(sorted(extra)))}')
        aimed = rules.aimed_elsewhere(record, partner[1]["record"])
        if aimed:
            notes.append(f'<b>Compared with something else in the acceptance test&#58;</b> {e(", ".join(sorted(aimed)))}')
    if repeated_by:
        notes.append(f"<b>Repeated by&#58;</b> {e(', '.join(repeated_by))}")
    if record["weak"]:
        notes.append(f'<b>Weaker than its name&#58;</b> {e(record["weak"])}')
    if record["flags"]:
        notes.append(f'<b>Flags&#58;</b> {e(", ".join(record["flags"]))}')
    if test["status"] == "skipped":
        notes.append("<b>Skipped</b> in this run.")
    return f'<details class="tc-test">{head}<div class="tc-scroll"><table class="tc-pair">{rows}</table></div>{"".join(f"<p>{n}</p>" for n in notes)}</details>'


# --- one fork's page --------------------------------------------------------


def stop_section(doc, sums):
    others = [s for s in doc["suites"] if s["name"] != REFERENCE]
    if not others or not any(s["name"] == REFERENCE for s in doc["suites"]):
        return '<p>This reading holds one suite, so there is nothing to compare.</p>'
    total = sum(sums["verdicts"].values())
    out = [key(), bar(doc["service"], sums["verdicts"], max(total, 1)),
           '<p class="tc-nums">' + "".join(f'<span>{num("verdict " + v, sums["verdicts"].get(v, 0))} {e(v)}</span>' for v, _, _ in VERDICTS) + "</p>"]
    for kind, title, meaning in GROUPS:
        group = sums["groups"].get(kind)
        if not group:
            continue
        rows = ""
        for suite in others:
            for cls in suite["classes"]:
                if cls["group"] != kind:
                    continue
                held = Counter({t["name"]: t["repeat"]["verdict"] for t in cls["tests"] if t["repeat"]}.values())
                name = words(cls["name"]) + (f"<small>{e(suite['name'])}</small>" if len(others) > 1 else "")
                rows += (f'<tr><td class="tc-mono">{name}</td><td class="tc-mono">{words(cls["twin"]) or "none"}</td><td class="n">{sum(held.values())}</td>'
                         + "".join(f'<td class="n">{held.get(v, 0)}</td>' for v, _, _ in VERDICTS) + f'<td class="n">{secs(cls["seconds"])}</td></tr>')
        counts = f'{num(f"group {kind} classes", group["classes"])} {"class" if group["classes"] == 1 else "classes"}, {num(f"group {kind} tests", group["tests"])} {"test" if group["tests"] == 1 else "tests"}, {secs(group["seconds"])} seconds'
        out.append(f'<details class="tc-fold"{" open" if kind != "keep" else ""}><summary><b>{e(title)}</b> <span class="tc-dim">{counts}</span></summary><p>{e(meaning)}</p>'
                   '<div class="tc-scroll"><table class="tc-tbl"><thead><tr><th>Class</th><th>Acceptance class</th><th class="n">Tests</th><th class="n">Covered</th><th class="n">But for content type</th><th class="n">Sends nothing</th><th class="n">Keep</th><th class="n">Seconds</th></tr></thead>'
                   f"<tbody>{rows}</tbody></table></div></details>")
    out.append('<p class="tc-note"><b>This is a proposal.</b> Read both tests in source before a class is excluded in the fork&#39;s service descriptor.</p>')
    return "".join(out)


def findings_section(doc):
    out = []
    for f in doc["findings"]:
        tests = "".join(f"<li>{e(t)}</li>" for t in f["tests"])
        out.append(f'<div class="tc-find"><p><b>{e(f["title"])}</b> <span class="tc-chip">{e(f["severity"])}</span>{f" <span class=tc-dim>{e(f["suite"])}</span>" if f["suite"] else ""}</p><p>{e(f["detail"])}</p>'
                   + (f'<details class="tc-test"><summary><span class="tc-t">{plural(len(f["tests"]), "test")}</span></summary><ul class="tc-mono">{tests}</ul></details>' if tests else "") + "</div>")
    if not out:
        out.append("<p>The reading reports no test that is weaker than its name.</p>")
    return f'<p class="tc-nums"><span>{num("findings", len(doc["findings"]))} {"finding" if len(doc["findings"]) == 1 else "findings"}</span></p>' + "".join(out)


def gaps_section(doc):
    if not doc["gaps"]:
        return "<p>The reading reports nothing here.</p>"
    items = "".join(f'<li>{e(g["text"])}' + (f'<br><span class="tc-dim tc-mono">{e(", ".join(g["rows"]))}</span>' if g["rows"] else "") + "</li>" for g in doc["gaps"])
    return f'<p class="tc-nums"><span>{num("gaps", len(doc["gaps"]))} {"gap" if len(doc["gaps"]) == 1 else "gaps"}</span></p><ul class="tc-gaps">{items}</ul>'


def matrix_section(doc, sums):
    names = [s["name"] for s in doc["suites"]]
    marks, landed = {}, {}
    twins = {}
    for suite in doc["suites"]:
        for cls, test in tests_in(suite):
            repeat = test["repeat"]
            ref = (suite["name"], f'{cls["name"]}.{test["name"]}')
            if repeat and repeat["twin"]:
                mark = "same" if repeat["verdict"] in ("covered",) else "part"
                marks[ref] = mark
                twins.setdefault((REFERENCE, f'{cls["twin"]}.{repeat["twin"]}'), mark)
            for call in under_test(test["record"]) if test["record"] else []:
                if len(call["status"]) == 1:
                    spot = landed.setdefault((f'{call["verb"]} {call["path"]} :: {call["status"][0]}', suite["name"]), {})
                    spot.setdefault(ref[1], (test, call))
    marks = {**twins, **marks}
    index = {(s["name"], f'{c["name"]}.{t["name"]}'): t for s in doc["suites"] for c, t in tests_in(s)}
    out = ['<p class="tc-key">' + "".join(f'<span><i class="{c}"></i>{said}</span>' for c, said in MARKS.items()) + "</p>",
           '<p class="tc-nums">' + f'<span>{num("rows", sums["rows"])} rows</span><span>{num("documented", sums["documented"])} in the published contract</span>'
           + "".join(f'<span>{num("split " + k, sums["split"].get(k, 0))} {e(label)}</span>' for k, label in
                     [*((n, f"{n} stronger") for n in names), ("equal", "equal"), ("untested", "untested")] + ([("unread", "unread")] if sums["split"].get("unread") else [])) + "</p>"]
    operations = {}
    for row in doc["rows"]:
        operations.setdefault(row["id"].partition(" :: ")[0], []).append(row)
    for operation, rows in operations.items():
        held = Counter(sums["category"][r["id"]] for r in rows)
        chips = "".join(f'<span class="tc-chip">{held[k]} {e(label)}</span>' for k, label in [*((n, f"{n} stronger") for n in names), ("equal", "equal"), ("unread", "unread"), ("untested", "untested")] if held.get(k))
        body = ""
        for row in rows:
            cells = ""
            for name in names:
                cell = row["suites"].get(name)
                found = dict(landed.get((row["id"], name), {}))
                for cited in (cell or {}).get("tests", []):
                    if cited not in found and (name, cited) in index:
                        found[cited] = (index[(name, cited)], None)
                items = ""
                for ref, (test, call) in found.items():
                    record = test["record"]
                    grade = call["grade"] if call else cell["grade"]
                    if test["status"] == "empty":
                        grade = 0
                    text = e(record["intent"]) if record else e(ref)
                    query = f'<span class="tc-mono">?{e(", ".join(call["query"]))}</span> &middot; ' if call and call["query"] else ""
                    mark = marks.get((name, ref), "only")
                    items += (f'<li><i class="{mark}" role="img" aria-label="{MARKS[mark]}"></i><span title="{e(ref)}">{text} <span class="tc-g">S{"?" if grade is None else grade}</span>'
                              f'<small>{query}checks {e(checks_of(record)) if record else "unknown"}</small></span></li>')
                top = f'<span class="tc-g" data-g="{e(row["id"])}|{e(name)}">S{"?" if cell["grade"] is None else cell["grade"]} {GRADES[cell["grade"]]}</span>' if cell else '<span class="tc-dim">untested</span>'
                cells += f"<td>{top}{f'<ul>{items}</ul>' if items else ''}</td>"
            added = "" if row["documented"] else '<small>not in the contract</small>'
            body += f'<tr><td class="tc-mono">{e(row["id"].partition(" :: ")[2])}{added}</td>{cells}</tr>'
        out.append(f'<details class="tc-fold"><summary><code>{e(operation)}</code> <span class="tc-chips">{chips}</span></summary><div class="tc-scroll"><table class="tc-tbl tc-mx"><thead><tr><th>Response</th>'
                   + "".join(f"<th>{e(n)}</th>" for n in names) + f"</tr></thead><tbody>{body}</tbody></table></div></details>")
    return "".join(out)


def tests_section(doc, sums):
    reference = {c["name"]: c for s in doc["suites"] if s["name"] == REFERENCE for c in s["classes"]}
    repeated = {}
    for suite in doc["suites"]:
        for cls, test in tests_in(suite):
            if test["repeat"] and test["repeat"]["twin"]:
                repeated.setdefault((cls["twin"], test["repeat"]["twin"]), []).append(f'{suite["name"]} {cls["name"]}.{test["name"]}')
    out = []
    for suite in doc["suites"]:
        held = sums["suites"][suite["name"]]
        order = [s for s in rules.STATUSES if held.get(s)]
        counts = f'{num(suite["name"] + " tests", sum(held.values()))} tests&#58; ' + ", ".join(f'{num(suite["name"] + " " + s, held[s])} {s}' for s in order)
        out.append(f'<h3>{e(suite["name"])}</h3><p class="tc-nums"><span>{counts}</span><span>{num(suite["name"] + " hollow", sums["hollow"][suite["name"]])} pass and prove nothing</span></p>')
        for cls in suite["classes"]:
            blocks = ""
            for test in cls["tests"]:
                partner = None
                if test["repeat"] and test["repeat"]["twin"]:
                    other = reference.get(cls["twin"])
                    match = max((t for t in other["tests"] if t["name"] == test["repeat"]["twin"]), key=lambda t: t["record"] is not None, default=None) if other else None
                    partner = (other, match) if match else None
                again = repeated.get((cls["name"], test["name"]), []) if suite["name"] == REFERENCE else []
                blocks += test_block(suite["name"], cls, test, partner, list(dict.fromkeys(again)))
            out.append(f'<details class="tc-fold"><summary><span class="tc-mono"><b>{e(cls["name"])}</b></span> <span class="tc-dim">{plural(len(cls["tests"]), "test")}, {secs(cls["seconds"])} seconds</span></summary>{blocks}</details>')
    return "".join(out)


def notes_of(doc):
    """What a reader has to know before trusting the counts."""
    notes = []
    for suite in doc["suites"]:
        name = e(suite["name"])
        if not suite["passed"]:
            notes.append(f"The {name} suite did not pass in this run. A test that did not finish can make its match look like one to keep.")
        if suite["client_map_missing"]:
            notes.append(f'The {name} suite uses client library {e(suite["client_map_missing"])}, which the tool has no map for. No test that calls it is counted as covered.')
        if suite["unread"]:
            notes.append(f'Could not be read in the {name} suite&#58; <span class="tc-mono">{e(", ".join(suite["unread"]))}</span>.')
        if suite["excluded"]:
            notes.append(f'The service descriptor leaves out of the {name} suite&#58; <span class="tc-mono">{e(", ".join(suite["excluded"]))}</span>.')
    return notes


def front(title):
    # Left out of the site's search: one large page can add a third to the index.
    return f"---\ntitle: {title}\nsearch:\n  exclude: true\n---\n\n# {title}\n\n"


def block(content):
    if "\n" in content:
        raise ValueError("a page block holds a line break")
    return f'<div class="tc">{content}</div>\n\n'


def fork_page(service, doc, sums):
    reading, check = doc["reading"], doc["source_check"]
    commits = list(dict.fromkeys(s["commit"] for s in doc["suites"] if s["commit"]))
    shown = []
    for commit in commits:
        link = f"https://github.com/Azure/osdu-spi-{service}/tree/{e(commit)}"
        shown.append(e(commit[:8]) if service in PRIVATE_REPOS else f'<a href="{link}"><code>{e(commit[:8])}</code></a>')
    parts = [f'Read {day(reading["date"])} at commit {" and ".join(shown) or "unknown"} by {e(reading["model"])}']
    top = f'<p class="tc-dim">{" &middot; ".join(parts)}. Calls come from reading the source, not from a request log.</p>'
    who, stoppable = {"AI agent": "An AI agent", "person": "A person"}[check["by"]], len(rules.could_stop(doc))
    top += (f'<p class="tc-dim">{who} compared {num("checked", check["checked"])} of {num("records", len(rules.records(doc)))} records with the source and found {num("wrong", check["wrong"])} wrong'
            + (f', and checked the verdict of all {num("stoppable", stoppable)} tests in classes that could stop' if stoppable else "") + ". "
            + f'A reading can be merged without a second person&#39;s approval. <a href="https://github.com/Azure/osdu-spi/commits/main/doc/tests/{service}.json">History of this reading</a>.</p>')
    notes = notes_of(doc)
    if notes:
        top += '<ul class="tc-warn">' + "".join(f"<li>{n}</li>" for n in notes) + "</ul>"
    return (front(service) + STYLE + block(top)
            + "## Which classes could stop\n\n" + block(stop_section(doc, sums))
            + "## Findings\n\n" + block(findings_section(doc))
            + "## What no test checks\n\n" + block(gaps_section(doc))
            + "## Contract matrix\n\n" + block(matrix_section(doc, sums))
            + "## All tests\n\n" + block(tests_section(doc, sums)))


def stub_page(service, why, date):
    text = {"missing": "This fork has no published reading.", "refused": "This fork&#39;s reading could not be used, so its results are not shown."}[why]
    return front(service) + STYLE + block(f'<p data-stub="{why}">{text}</p><p class="tc-dim">Page written {day(date)}.</p>')


def overview(held, states, date):
    top = max((sum(s["verdicts"].values()) for _, s in held.values()), default=1) or 1
    rows, all_v = "", Counter()
    for fork in FORKS:
        link = f'<a href="{fork}/">{fork}</a>'
        if fork not in held:
            rows += f'<tr><td>{link}</td><td colspan="7" class="tc-dim">{"Its reading could not be used" if states[fork] == "refused" else "No reading"}</td></tr>'
            continue
        doc, sums = held[fork]
        v = sums["verdicts"]
        all_v.update(v)
        stop = sums["groups"].get("nothing lost")
        flags = "".join(f"<small>{t}</small>" for t in (
            "a suite did not pass" if not all(s["passed"] for s in doc["suites"]) else "", "client map missing" if any(s["client_map_missing"] for s in doc["suites"]) else "") if t)
        cells = "".join(f'<td class="n">{num(fork + " " + k, v.get(k, 0))}</td>' for k, _, _ in VERDICTS)
        rows += (f'<tr><td>{link}{flags}</td><td>{bar(fork, v, top)}</td>{cells}<td>{plural(stop["classes"], "class") + ", " + plural(stop["tests"], "test") if stop else "none"}</td><td>{day(doc["reading"]["date"])}</td></tr>')
    total = sum(all_v.values())
    lead = (f'<p>{len(held)} of {len(FORKS)} forks {"has" if len(held) == 1 else "have"} a reading. Of {num("all", total)} integration tests read, {num("all covered", all_v["covered"])} repeat an acceptance test completely and {num("all silent", all_v["sends nothing"])} send no request.</p>'
            if held else f"<p>None of the {len(FORKS)} forks has a reading.</p>")
    meaning = "".join(f'<tr><td><span class="tc-chip"><i class="{c}"></i>{e(v)}</span></td><td>{t}</td></tr>' for (v, c, _), t in zip(VERDICTS, (
        "An acceptance test sends the same input, and this test checks nothing more.", "The same, except that this test also checks the response&#39;s content type.",
        "The test sends no request. It is empty, or a setting or exclusion turns it off.", "Everything else, including any test the tool could not compare.")))
    grades = "".join(f'<tr><td><span class="tc-g">S{g}</span></td><td>{t}</td></tr>' for g, t in ((0, "Nothing."), (1, "The status code."), (2, "The response&#39;s body or headers."), (3, "State read back after a write.")))
    return (front("Tests") + STYLE
            + block('<p>What each service fork&#39;s test suites prove, from its last published reading.</p>' + lead + key()
                    + '<div class="tc-scroll"><table class="tc-tbl tc-ov"><thead><tr><th>Fork</th><th>Integration tests</th><th class="n">Covered</th><th class="n">But for content type</th><th class="n">Sends nothing</th><th class="n">Keep</th><th>Could stop, nothing lost</th><th>Read</th></tr></thead>'
                    + f"<tbody>{rows}</tbody></table></div>")
            + "## Verdicts\n\n" + block(f'<table class="tc-tbl"><tbody>{meaning}</tbody></table><p class="tc-note"><b>A covered verdict is a proposal.</b> Someone reads both tests in source before a class is stopped.</p>')
            + "## Grades\n\n" + block(f'<p>What a test proves about one response in the service&#39;s contract.</p><table class="tc-tbl"><tbody>{grades}</tbody></table>')
            + block(f'<p class="tc-dim">Page written {day(date)}.</p>'))


STYLE = "<style>" + re.sub(r"\s*\n\s*", "", """
.tc{--cov:#7b3fb0;--kp:#008c7a;--ln:#8a949e;--soft:var(--md-default-fg-color--lightest);--dim:var(--md-default-fg-color--light);font-size:.7rem;line-height:1.5}
[data-md-color-scheme=slate] .tc{--cov:#a673e0;--kp:#00a888;--ln:#8f99a6}
.md-typeset .tc p{margin:.5em 0}.md-typeset .tc h3{margin:1.4em 0 .3em}.tc-dim{color:var(--dim)}
.md-typeset .tc small{display:block;font-size:.6rem;color:var(--dim);line-height:1.4;opacity:1}
.tc-mono,.tc-id{font-family:var(--md-code-font-family);font-size:.62rem;overflow-wrap:anywhere}
.tc-key,.tc-nums{display:flex;flex-wrap:wrap;gap:.2em 1.4em}.tc-key{font-size:.62rem;color:var(--dim)}
.tc-key i,.tc-chip i,.tc-mx li>i{display:inline-block;width:.6rem;height:.6rem;border-radius:2px;margin-right:.35em;vertical-align:-1px;flex:none;box-sizing:border-box}
.tc i.cov,.tc i.same{background:var(--cov)}.tc i.cty{background:color-mix(in srgb,var(--cov) 45%,transparent)}.tc i.kp{background:var(--kp)}
.tc i.nil{background:repeating-linear-gradient(135deg,var(--ln) 0 1.5px,transparent 1.5px 5px);box-shadow:inset 0 0 0 1px var(--ln)}
.tc i.part{border:2px solid var(--cov)}.tc i.only{border:1px solid var(--ln)}
.tc-bar{display:flex;gap:2px;height:.7rem;min-width:6rem}.tc-bar i{display:block;border-radius:2px;min-width:2px}
.tc-scroll{overflow-x:auto;margin:.5em 0}
.md-typeset .tc table{display:table;width:100%;border-collapse:collapse;border:0;font-size:.64rem;margin:0}
.md-typeset .tc th,.md-typeset .tc td{text-align:left;vertical-align:top;padding:.45em .7em;border:0;border-bottom:1px solid var(--soft);background:none;color:inherit;min-width:0}
.md-typeset .tc th{font-weight:600;color:var(--dim)}.md-typeset .tc .n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.md-typeset .tc thead .n{white-space:normal}.md-typeset .tc td b{font-weight:inherit}
.md-typeset .tc .tc-tbl .tc-mono{overflow-wrap:break-word}.tc-ov td:nth-child(2){width:26%;min-width:7rem}.tc-ov td:first-child>a,.tc-ov td:last-child{white-space:nowrap}.md-typeset .tc-ov th,.md-typeset .tc-ov td{padding-left:.4em;padding-right:.4em}.tc-mx td:first-child{width:5.5rem}
.md-typeset .tc-mx ul,.md-typeset .tc-pair ol,.md-typeset .tc-find ul{list-style:none;margin:.3em 0 0;padding:0}
.md-typeset .tc-mx li,.md-typeset .tc-pair li,.md-typeset .tc-find li{margin:0 0 .5em}.tc-mx li{display:flex}.tc-mx li>i{margin-top:.2em}
.tc-pair .side{color:var(--dim)}.tc-role{font-style:italic}.md-typeset .tc .tc-pair{table-layout:fixed}.md-typeset .tc-pair th:first-child{width:4.2rem;padding-left:0}.md-typeset .tc-pair td{overflow-wrap:anywhere}
.md-typeset .tc code{border:0;box-shadow:none;font-size:.62rem;overflow-wrap:anywhere;background:none;padding:0}
.tc-chip{display:inline-block;border:1px solid var(--soft);border-radius:1em;padding:0 .6em;font-size:.6rem;white-space:nowrap;color:var(--md-default-fg-color)}
.tc-chips{display:inline-flex;flex-wrap:wrap;gap:.3em}.tc-g{font-family:var(--md-code-font-family);font-size:.6rem;color:var(--dim);white-space:nowrap}
.md-typeset .tc details{border:0;border-top:1px solid var(--soft);border-radius:0;margin:0;padding:0;font-size:inherit;box-shadow:none;background:none;overflow:visible}
.md-typeset .tc summary{background:none;border:0;margin:0;padding:.55em 1.8rem .55em 0;font-weight:400;min-height:0}
.md-typeset .tc summary::before{display:none}.md-typeset .tc summary::after{top:.6em;right:.3rem}
.md-typeset .tc details[open]{padding-bottom:.6em}.md-typeset .tc .tc-test{margin-left:.8rem}
.tc-test summary{display:flex;flex-wrap:wrap;gap:.1em .8em;align-items:baseline}.tc-test .tc-t{flex:1 1 14rem}.tc-test .tc-id{flex-basis:100%;color:var(--dim)}
@media(max-width:30rem){.md-typeset .tc-pair th,.md-typeset .tc-pair td{padding:.4em .3em}.md-typeset .tc-pair th:first-child{width:3.5rem}}
.tc-find{border-top:1px solid var(--soft);padding:.3em 0}.md-typeset .tc-gaps li{margin-bottom:.4em}
.md-typeset .tc .tc-warn{border-left:3px solid #c77700;margin:.8em 0;padding:.2em 0 .2em .9em;list-style:none}.md-typeset .tc .tc-warn li{margin:.2em 0}.tc-note{border-left:3px solid var(--soft);padding-left:.9em}
""".strip()) + "</style>\n\n"


# --- reading the files ------------------------------------------------------


def load(path, fork):
    """(reading, why not). The reason names a rule and never a value."""
    if not path.exists():
        return None, None
    if path.is_symlink() or not path.is_file():
        return None, "not a plain file"
    if path.stat().st_size > MAX_BYTES:
        return None, f"over {MAX_BYTES // 1024 // 1024} MB"
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, RecursionError):
        return None, "not JSON"
    found = rules.problems(doc, publishing=True)
    if not found and doc["service"] != fork:
        found = ["service: another fork's reading"]
    return (None, "; ".join(found[:3]) + (f"; {len(found) - 3} more" if len(found) > 3 else "")) if found else (doc, None)


def write_pages(readings, out, date, warn):
    held, states, pages = {}, {}, {}
    for fork in FORKS:
        doc, why = load(readings / f"{fork}.json", fork)
        states[fork] = "read" if doc else "refused" if why else "missing"
        if doc:
            try:
                sums = tally(doc)
                pages[fork] = fork_page(fork, doc, sums)
                held[fork] = (doc, sums)
            except Exception as exc:  # noqa: BLE001
                states[fork], why = "refused", f"could not be drawn ({type(exc).__name__})"
        if fork not in held:
            pages[fork] = stub_page(fork, states[fork], date)
            if why:
                warn(f"{fork}.json", why)
    # One line for all of them: a run shows ten annotations at most, and a refused file must be among them.
    missing = [f for f in FORKS if states[f] == "missing"]
    if missing:
        warn("", f"no reading for {', '.join(missing)}")
    pages["index"] = overview(held, states, date)
    for path in sorted(readings.glob("*")) if readings.is_dir() else []:
        if path.stem not in FORKS or path.suffix != ".json":
            warn(path.name, "not a fork's reading, so it was ignored")
    out.mkdir(parents=True, exist_ok=True)
    for name, text in pages.items():
        (out / f"{name}.md").write_text(text, encoding="utf-8")
    return states


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("readings", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--date", default=datetime.date.today().isoformat())
    args = p.parse_args(argv)
    # A file name is the one thing here a pull request picks freely.
    states = write_pages(args.readings, args.out, args.date, lambda name, why: print(f"::warning::doc/tests/{re.sub(r'[^A-Za-z0-9_.-]', '?', name)}: {why}"))
    print(f"Wrote {len(states) + 1} pages: {sum(s == 'read' for s in states.values())} with a reading, {sum(s != 'read' for s in states.values())} stubs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
