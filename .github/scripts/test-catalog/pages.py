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

  pages.py READINGS OUT

Writes an overview and one page for each fork, 15 files in all, and always exits 0 once they are
written. A fork whose reading is missing or refused gets a stub, and the reason is a warning.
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
VERDICTS = (("covered", "cov", "covered", "An acceptance test sends the same request and checks at least as much."),
            ("covered but for content type", "cty", "covered except content type", "The same, but only this test checks the response's content type."),
            ("sends nothing", "nil", "sends nothing", "The test is empty or turned off."),
            ("keep", "kp", "keep", "No acceptance test checks as much, or the two could not be compared."))
STYLES, NAMES = {v: c for v, c, _, _ in VERDICTS}, {v: n for v, _, n, _ in VERDICTS}
GRADES = {0: "checks nothing", 1: "status only", 2: "body or headers", 3: "state read back", None: "could not be read"}
LOST = {
    "nothing": "Nothing is lost.", "sends no request": "Nothing is lost. It sends no request.",
    "content type": "The check of the response's content type is lost.",
    "class unread": "Unknown. The class could not be read.", "no match": "All of it is lost. No acceptance test sends this request.",
    "different input": "This input is no longer tested. The acceptance test sends something else.", "partition header": "This case is no longer tested. The acceptance test differs on the data-partition-id header.",
    "own checks": "Checks made only here are lost: ", "reads differ": "A check may be lost. Two readings of this test disagreed on whether a check is made only here.",
}
RUNS = {"excluded": "The descriptor leaves it out.", "disabled": "It is disabled in source.", "setting off": "A setting turns it off.", "empty": "Its body is empty."}
MAX_BYTES = 8 * 1024 * 1024


def e(value):
    """Text as HTML. The characters Markdown acts on are written as entities too."""
    return re.sub(r"[&<>\"'`\[\]{}*~|\\!#:@=]", lambda m: f"&#{ord(m.group())};", str(value))


def words(name):
    """A name that may break only between its words."""
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=_)(?=[A-Za-z0-9])|(?<=\.)(?=[A-Za-z])", "<wbr>", e(name))


def plural(n, noun):
    return f"{n} {noun}" if str(n) == "1" else f"{n} {noun}{'es' if noun.endswith('s') else 's'}"


def day(text):
    d = datetime.date.fromisoformat(text)
    return f"{d.day} {d:%b %Y}"


def anchor(suite, cls):
    return "class-" + re.sub(r"[^A-Za-z0-9_-]", "-", f"{suite}-{cls}")


def to_class(suite, cls):
    """A class name that opens the class further down the page."""
    return f'<a href="#{anchor(suite, cls)}">{words(cls)}</a>'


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


def table(head, rows, kind=""):
    """A table that looks like the site's own. A heading that starts with # is a column of numbers."""
    cells = "".join(f'<th class="n">{h[1:]}</th>' if h.startswith("#") else f"<th>{h}</th>" for h in head)
    return f'<div class="tc-scroll"><table class="tc-tbl{kind}"><thead><tr>{cells}</tr></thead><tbody>{rows}</tbody></table></div>'


def legend():
    rows = "".join(f'<tr><td class="tc-label"><i class="{c}"></i>{e(name.capitalize())}</td><td>{e(means)}</td></tr>' for _, c, name, means in VERDICTS)
    return table(["Label", "Meaning"], rows)


def key_line(counts):
    """The bar's key: each label with its count, linked to what the labels mean."""
    held = "".join(f'<span><i class="{STYLES[v]}"></i>{tallied({v: counts[v]}, "verdict ")}</span>' for v in STYLES if counts.get(v))
    return f'<p class="tc-key">{held}<a href="../#what-the-labels-mean">What the labels mean</a></p>'


def tallied(counts, key=None):
    """The labels as a phrase, such as 5 covered, 3 send nothing, 22 to keep."""
    said = {"covered": "covered", "covered but for content type": "covered except content type", "sends nothing": "send nothing", "keep": "to keep"}
    return ", ".join(f"{num(key + v, counts[v]) if key is not None else counts[v]} {'sends nothing' if v == 'sends nothing' and counts[v] == 1 else said[v]}" for v in STYLES if counts.get(v))


def bar(name, counts, top):
    parts = "".join(f'<i class="{c}" style="width:{100 * counts[v] / top:.2f}%" title="{counts[v]} {e(n)}"></i>' for v, c, n, _ in VERDICTS if counts.get(v))
    return f'<div class="tc-bar" role="img" aria-label="{e(name)}&#58; {e(tallied(counts))}">{parts}</div>'


def named(whats, most=None):
    """Checks as text. The names of headers and of fields share one word, and past `most` they are only counted."""
    out = [w for w in whats if not w.startswith(("header ", "field "))]
    for kind in ("header ", "field "):
        held = [w.removeprefix(kind) for w in whats if w.startswith(kind)]
        if len(held) == 1:
            out.append(kind + held[0])
        elif held:
            out.append(f"{len(held)} {kind.strip()}s" if most and len(held) > most else f"{kind.strip()}s " + ", ".join(held))
    return ", ".join(out)


def checks_of(record):
    return named([c["what"] for c in record["checks"]], 3) or "nothing"


def under_test(record):
    return [c for c in record["calls"] if c["role"] == "under test"]


def call_line(call):
    names = list(call["query"])
    parts = [f'<code>{e(call["verb"])} {e(call["path"]).replace("/", "/<wbr>")}{" ?" + e(", ".join(names)) if names else ""}</code>']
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
    """Every check, grouped by what it compares the response with. A constant is the usual case and goes unsaid."""
    held = {}
    for check in record["checks"]:
        held.setdefault(check["against"], []).append(check["what"])
    return "<br>".join(e(named(whats)) + ("" if against == "constant" else f' <span class="tc-dim">against {e(against)}</span>') for against, whats in held.items()) or "nothing"


def facts_of(record):
    """The facts a record gives, as table cells."""
    callers = list(dict.fromkeys(c["caller"] for c in under_test(record) or record["calls"]))
    return {
        "Caller": e(", ".join(callers) or "none"),
        "Calls": f'<ol>{"".join(map(call_line, record["calls"]))}</ol>' if record["calls"] else e(RUNS.get(record["runs"], "No request.")),
        "Checks": checks_cell(record),
    }


def idle(test):
    """A test with nothing to open: its record holds no call and no check."""
    return bool(test["record"]) and not test["record"]["calls"] and not test["record"]["checks"] and test["status"] != "skipped"


def alike_to(test, cls):
    """The idle tests of a class that share this one's description and label, itself included."""
    def key(t):
        return t["record"]["intent"], (t["repeat"] or {}).get("verdict")

    return [t for t in cls["tests"] if idle(t) and key(t) == key(test)] if idle(test) else [test]


def test_block(suite, cls, test, partner, repeated_by, alike=()):
    record, repeat = test["record"], test["repeat"]
    chip = ""
    if repeat:
        chip = f'<span class="tc-chip"><i class="{STYLES[repeat["verdict"]]}"></i>{e(NAMES[repeat["verdict"]])}</span>'
    elif test["status"] != "passed":
        chip = f'<span class="tc-chip">{e(test["status"])}</span>'
    case = f" case {test['case']}" if test["case"] is not None else ""
    title = e(record["intent"]) if record else {"failed": "Failed. Only its status is published.", "error": "Ended in an error. Only its status is published."}.get(test["status"], "Could not be read.")
    head = f'<summary><span class="tc-t">{title}</span>{chip}<span class="tc-id">{words(test["name"])}{e(case)}{"".join("<br>" + words(n) for n in alike)}</span></summary>'
    if not record:
        return f'<details class="tc-test">{head}</details>'
    if idle(test):
        return f'<div class="tc-test tc-flat">{head.replace("<summary>", "<div>").replace("</summary>", "</div>")}</div>'
    mine, theirs = facts_of(record), partner[1]["record"] if partner else None
    notes = []
    if repeat and repeat["verdict"] in ("keep", "covered but for content type"):
        notes.append(f'<b>If this test stops&#58;</b> {e(LOST[repeat["reason"]])}{e(named(repeat["only_here"], 3)) + "." if repeat["reason"] == "own checks" else ""}')
    if test["status"] == "skipped":
        notes.append("<b>Skipped</b> in this run.")
    if theirs:
        other = facts_of(theirs)
        rows = (f'<tr class="tc-head"><th></th><th>{e(suite.capitalize())}</th><th>{REFERENCE.capitalize()}<small>{to_class(REFERENCE, partner[0]["name"])}<br>{words(partner[1]["name"])}</small></th></tr>')
        rows += "".join(f"<tr><th>{k}</th><td>{mine[k]}</td><td>{other[k]}</td></tr>" for k in mine if k != "Caller" or mine[k] != other[k])
    else:
        rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in mine.items())
    after = []
    if theirs and repeat["verdict"].startswith("covered"):
        extra = rules.checks_beyond(record, theirs) - ({"content type"} if repeat["verdict"] != "covered" else set())
        if extra:
            after.append(f'<b>Named differently in the two tests&#58;</b> {e(", ".join(sorted(extra)))}')
        aimed = rules.aimed_elsewhere(record, theirs)
        if aimed:
            after.append(f'<b>Compared with something else in the acceptance test&#58;</b> {e(", ".join(sorted(aimed)))}')
    if repeated_by:
        after.append(f"<b>Repeated by&#58;</b> {', '.join(map(words, repeated_by))}")
    if record["weak"]:
        after.append(f'<b>Weaker than its name&#58;</b> {e(record["weak"])}')
    if record["flags"]:
        after.append(f'<b>Watch for&#58;</b> {e(", ".join(record["flags"]))}')
    return (f'<details class="tc-test">{head}{"".join(f"<p>{n}</p>" for n in notes)}<div class="tc-scroll"><table class="tc-pair{" tc-two" if theirs else ""}">{rows}</table></div>'
            f'{"".join(f"<p>{n}</p>" for n in after)}</details>')


# --- one fork's page --------------------------------------------------------


def comparable(doc):
    held = [s["name"] for s in doc["suites"]]
    return REFERENCE in held and len(held) > 1


def lead(doc, sums):
    """The page's answer in one or two sentences."""
    if not comparable(doc):
        return "This fork has one suite, so there is nothing to compare."
    groups = sums["groups"]
    total, free, near = sum(g["classes"] for g in groups.values()), groups.get("nothing lost"), groups.get("content type lost")
    could = [g for g in (free, near) if g]
    if not could:
        return f'<b>None of the {total} integration classes could stop.</b> Each has at least one test to keep.'
    count = sum(g["classes"] for g in could)
    if free and near:
        cost = f'{num("group nothing lost classes", free["classes"])} would lose nothing, and {num("group content type lost classes", near["classes"])} would lose only a content-type check.'
    else:
        cost = "Nothing would be lost." if free else "Only a content-type check would be lost."
    return f'<b>{num("could stop classes", count)} of {num("classes", total)} integration classes could stop.</b> {cost}'


def stop_section(doc, sums):
    if not comparable(doc):
        return ""
    others = [s for s in doc["suites"] if s["name"] != REFERENCE]

    def label(suite, cls):
        return to_class(suite["name"], cls["name"]) + (f" ({e(suite['name'])})" if len(others) > 1 else "")

    # With one answer for every class, the sentence above the table has said it.
    rows, mixed = "", len(sums["groups"].keys() - {"keep"}) > 1
    for kind, lost in (("nothing lost", "Nothing"), ("content type lost", "A content-type check")):
        for suite, cls in ((s, c) for s in others for c in s["classes"] if c["group"] == kind):
            verdicts = {t["name"]: t["repeat"]["verdict"] for t in cls["tests"] if t["repeat"]}
            by = "sends no request" if set(verdicts.values()) == {"sends nothing"} else f"repeats {to_class(REFERENCE, cls['twin'])}"
            rows += f'<tr><td>{label(suite, cls)}<small>{by}</small></td>{f"<td>{lost}</td>" if mixed else ""}<td class="n">{len(verdicts)}</td><td class="n">{"under 1" if cls["seconds"] < 1 else format(cls["seconds"], ",.0f")}</td></tr>'
    out = [table(["Class", *(["What is lost"] if mixed else []), "#Tests", "#Seconds"], rows)] if rows else []
    out.append(f'<h3>All {sum(sums["verdicts"].values())} integration tests</h3>' + bar(doc["service"], sums["verdicts"], max(sum(sums["verdicts"].values()), 1)) + key_line(sums["verdicts"]))
    kept = [(s, c, Counter({t["name"]: t["repeat"]["verdict"] for t in c["tests"] if t["repeat"]}.values())) for s in others for c in s["classes"] if c["group"] == "keep"]
    if kept:
        shown = [v for v in ("keep", "covered", "covered but for content type", "sends nothing") if v == "keep" or any(held[v] for _, _, held in kept)]
        body = "".join(f'<tr><td>{label(s, c)}</td>' + "".join(f'<td class="n">{held[v]}</td>' for v in shown) + "</tr>" for s, c, held in kept)
        out.append(f'<details class="tc-fold"><summary><b>{num("group keep classes", len(kept))} {"class" if len(kept) == 1 else "classes"} to keep</b></summary>'
                   + table(["Class", *("#" + e(NAMES[v].capitalize()) for v in shown)], body) + "</details>")
    return "".join(out)


def findings_section(doc):
    out = ""
    for f in sorted(doc["findings"], key=lambda f: rules.SEVERITIES.index(f["severity"]) if f["severity"] in rules.SEVERITIES else 9):
        tests = "".join(f"<li>{words(t)}</li>" for t in f["tests"])
        out += (f'<details class="tc-fold"><summary><b>{e(f["title"])}</b> <span class="tc-dim">{e(f["suite"] + ", " if f["suite"] else "")}{e(f["severity"])} severity</span></summary><p>{e(f["detail"])}</p>'
                + (f'<ul class="tc-mono tc-dim">{tests}</ul>' if tests else "") + "</details>")
    return out or "<p>None found.</p>"


def gaps_section(doc):
    return "<ul>" + "".join(f'<li>{e(g["text"])}</li>' for g in doc["gaps"]) + "</ul>" if doc["gaps"] else "<p>None found.</p>"


def in_order(doc):
    """The suites with the one that could stop first."""
    return sorted(doc["suites"], key=lambda s: s["name"] == REFERENCE)


def matrix_section(doc, sums):
    names = [s["name"] for s in in_order(doc)]
    landed = {}
    for suite in doc["suites"]:
        for cls, test in tests_in(suite):
            ref = f'{cls["name"]}.{test["name"]}'
            for call in under_test(test["record"]) if test["record"] else []:
                if len(call["status"]) == 1:
                    spot = landed.setdefault((f'{call["verb"]} {call["path"]} :: {call["status"][0]}', suite["name"]), {})
                    spot.setdefault(ref, (test, call))
    index = {(s["name"], f'{c["name"]}.{t["name"]}'): t for s in doc["suites"] for c, t in tests_in(s)}
    published = [r for r in doc["rows"] if r["documented"]] or doc["rows"]
    untested = sum(sums["category"][r["id"]] == "untested" for r in published)
    of = f'{num("published", len(published))} {"published " if sums["documented"] else ""}{"response" if len(published) == 1 else "responses"}'
    out = [f'<p>{num("untested", untested)} of {of} {"is" if untested == 1 else "are"} untested.</p>'] if untested else []
    operations, folds = {}, {True: [], False: []}
    for row in doc["rows"]:
        operations.setdefault(row["id"].partition(" :: ")[0], []).append(row)
    for operation, rows in operations.items():
        held = Counter(sums["category"][r["id"]] for r in rows)
        loose = held.get("untested", 0)
        chips = ", ".join(filter(None, (("untested" if loose == len(rows) else f"{loose} of {len(rows)} untested") if loose else "", f'{held["unread"]} could not be read' if held.get("unread") else "")))
        listed = any(r["documented"] for r in rows)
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
                    about = ["skipped in this run"] if test["status"] == "skipped" else []
                    about += [f'?{", ".join(call["query"])}'] if call and call["query"] else []
                    about += [f"checks {checks_of(record)}"] if record and cell and cell["grade"] != 1 else []
                    items += f'<li title="{e(ref)}">{e(record["intent"]) if record else e(ref)}{f'<small>{" &middot; ".join(map(e, about))}</small>' if about else ""}</li>'
                top = f'<b data-g="{e(row["id"])}|{e(name)}">{GRADES[cell["grade"]].capitalize()}</b>' if cell else '<span class="tc-dim">Untested</span>'
                cells += f"<td>{top}{f'<ul>{items}</ul>' if items else ''}</td>"
            added = "<small>not in the contract</small>" if listed and not row["documented"] else ""
            body += f'<tr><td class="tc-mono">{e(row["id"].partition(" :: ")[2])}{added}</td>{cells}</tr>'
        folds[listed].append(f'<details class="tc-fold"><summary><code>{e(operation)}</code> <span class="tc-dim">{chips}</span></summary>'
                             + table(["Response", *(e(n.capitalize()) for n in names)], body, " tc-mx") + "</details>")
    out += folds[True]
    if folds[True] and folds[False]:
        out.append(f'<details class="tc-fold"><summary><b>{plural(len(folds[False]), "request")} not in the published contract</b></summary>{"".join(folds[False])}</details>')
    else:
        out += folds[False]
    return "".join(out)


def tests_section(doc, sums):
    reference = {c["name"]: c for s in doc["suites"] if s["name"] == REFERENCE for c in s["classes"]}
    repeated = {}
    for suite in doc["suites"]:
        for cls, test in tests_in(suite):
            if test["repeat"] and test["repeat"]["twin"] and test["repeat"]["verdict"] != "keep":
                repeated.setdefault((cls["twin"], test["repeat"]["twin"]), []).append(f'{suite["name"]} {cls["name"]}.{test["name"]}')
    out, order_of = [], {v: i for i, v in enumerate(("keep", "covered but for content type", "covered", "sends nothing"))}
    for suite in in_order(doc):
        held = sums["suites"][suite["name"]]
        order = [s for s in rules.STATUSES if held.get(s)]
        counts = f'{num(suite["name"] + " tests", sum(held.values()))} tests&#58; ' + ", ".join(f'{num(suite["name"] + " " + s, held[s])} {s}' for s in order)
        silent = sums["hollow"][suite["name"]] - held.get("empty", 0)
        left = f'<p class="tc-dim">Excluded in the service descriptor&#58; {e(", ".join(suite["excluded"]))}</p>' if suite["excluded"] else ""
        out.append(f'<h3>{e(suite["name"].capitalize())}</h3><p>{counts}.' + (f' {num(suite["name"] + " hollow", silent)} passed but {"checks" if silent == 1 else "check"} nothing.' if silent else "") + "</p>" + left)
        for cls in sorted(suite["classes"], key=lambda c: c["group"] == "keep"):
            blocks = ""
            for test in sorted(cls["tests"], key=lambda t: order_of[t["repeat"]["verdict"]] if t["repeat"] else -1):
                first, *others = alike_to(test, cls)
                if test is not first:
                    continue
                partner = None
                if test["repeat"] and test["repeat"]["twin"]:
                    other = reference.get(cls["twin"])
                    match = max((t for t in other["tests"] if t["name"] == test["repeat"]["twin"]), key=lambda t: t["record"] is not None, default=None) if other else None
                    partner = (other, match) if match else None
                again = repeated.get((cls["name"], test["name"]), []) if suite["name"] == REFERENCE else []
                blocks += test_block(suite["name"], cls, test, partner, list(dict.fromkeys(again)), [t["name"] for t in others])
            said = tallied(Counter({t["name"]: t["repeat"]["verdict"] for t in cls["tests"] if t["repeat"]}.values()))
            out.append(f'<details class="tc-fold" id="{anchor(suite["name"], cls["name"])}"><summary><b>{words(cls["name"])}</b> '
                       f'<span class="tc-dim">{said or plural(len(cls["tests"]), "test")}</span></summary>{blocks}</details>')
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
    return notes


def front(title):
    # Left out of the site's search: one large page can add a third to the index.
    return f"---\ntitle: {title}\nsearch:\n  exclude: true\n---\n\n# {title}\n\n"


def block(content):
    if "\n" in content:
        raise ValueError("a page block holds a line break")
    return f'<div class="tc">{content}</div>\n\n'


def fork_page(service, doc, sums):
    reading = doc["reading"]
    shown = []
    for commit in dict.fromkeys(s["commit"] for s in doc["suites"] if s["commit"]):
        code = f"<code>{e(commit[:8])}</code>"
        shown.append(code if service in PRIVATE_REPOS else f'<a href="https://github.com/Azure/osdu-spi-{service}/tree/{e(commit)}">{code}</a>')
    top = f'<p>{lead(doc, sums)}</p><p class="tc-dim tc-when">{day(reading["date"])}{", commit " + " and ".join(shown) if shown else ""}</p>'
    notes = notes_of(doc)
    if notes:
        top += '<ul class="tc-warn">' + "".join(f"<li>{n}</li>" for n in notes) + "</ul>"
    stop = stop_section(doc, sums)
    return (front(service) + STYLE + block(top)
            + ("## Which classes could stop\n\n" + block(stop) if stop else "")
            + "## Weak tests\n\n" + block(findings_section(doc))
            + "## What no test checks\n\n" + block(gaps_section(doc))
            + "## Responses each suite checks\n\n" + block(matrix_section(doc, sums))
            + "## All tests\n\n" + block(tests_section(doc, sums)))


def stub_page(service, why):
    text = {"missing": "No results yet.", "refused": "The results for this fork could not be used."}[why]
    return front(service) + STYLE + block(f'<p data-stub="{why}">{text}</p>')


def overview(held, states):
    rows = ""
    for fork, (doc, sums) in held.items():
        v, free, near = sums["verdicts"], sums["groups"].get("nothing lost"), sums["groups"].get("content type lost")
        flags = "".join(f"<small>{t}</small>" for t in (
            "a suite did not pass" if not all(s["passed"] for s in doc["suites"]) else "", "client map missing" if any(s["client_map_missing"] for s in doc["suites"]) else "") if t)
        stop = f'{plural(free["classes"], "class")}, {plural(free["tests"], "test")}' if free else f'{plural(near["classes"], "class")}, {plural(near["tests"], "test")}' if near else "None"
        stop += f'<small>{str(near["classes"]) + " more " if free else ""}would lose a content-type check</small>' if near else ""
        rows += f'<tr><td><a href="{fork}/">{fork}</a>{flags}</td><td>{stop}</td><td>{bar(fork, v, max(sum(v.values()), 1))}<small>{tallied(v, fork + " ")}</small></td><td class="tc-date">{day(doc["reading"]["date"])}</td></tr>'
    body = "<p>Integration test classes that each service fork could stop, because its acceptance tests already cover them.</p>"
    if held:
        body += table(["Fork", "Classes that could stop", "Integration tests", "Updated"], rows, " tc-ov")
    for state, said in (("missing", "No results yet"), ("refused", "Results could not be used")):
        names = [f for f in FORKS if states[f] == state]
        if names:
            body += f'<p data-state="{state}">{said}&#58; {", ".join(names)}.</p>'
    return (front("Tests") + STYLE + block(body) + "## What the labels mean\n\n"
            + block(legend() + '<p class="tc-dim">These labels are suggestions from an AI review. Compare the two tests before you stop a class.</p>'))


STYLE = "<style>" + re.sub(r"\s*\n\s*", "", """
.tc{--cov:#1976d2;--cty:#90caf9;--nil:#90a4ae;--kp:#dce3e8;--line:var(--md-default-fg-color--lightest);--dim:#5f6b76}
[data-md-color-scheme=slate] .tc{--cov:#3b82f6;--cty:#93c5fd;--nil:#64748b;--kp:#3f4a5c;--dim:#a9b4c2}
.tc-dim,.md-typeset .tc small{color:var(--dim)}.md-typeset .tc small{display:block;font-size:.92em;line-height:1.5;opacity:1}
.md-typeset .tc h3{margin:1.8em 0 .6em}.md-typeset .tc .tc-mono,.tc-id{font-family:var(--md-code-font-family);font-size:.68rem;overflow-wrap:break-word}.md-typeset .tc .tc-mono small{font-size:1em}
.tc-scroll{overflow-x:auto;margin:1em 0}
.md-typeset .tc table{display:table;width:100%;margin:0;border-collapse:separate;border-spacing:0;border:1px solid var(--line);border-radius:4px;overflow:hidden;font-size:.68rem;line-height:1.55;background:none}
.md-typeset .tc th,.md-typeset .tc td{min-width:0;padding:.75em 1em;border:0;border-top:1px solid var(--line);text-align:left;vertical-align:top;background:none}
.md-typeset .tc thead th{border-top:0;background:var(--md-primary-fg-color);color:#fff;font-weight:600;white-space:normal}
.md-typeset .tc .n{text-align:right;font-variant-numeric:tabular-nums}.md-typeset .tc td b,.md-typeset .tc b[data-n]{font-weight:inherit}.tc-date{white-space:nowrap}.md-typeset .tc .tc-when{margin-top:-.6em;font-size:.72rem}
.md-typeset .tc .tc-label{white-space:nowrap}.tc i{display:inline-block;width:.75rem;height:.75rem;margin-right:.6em;border-radius:2px;vertical-align:-.12rem}
.tc i.cov{background:var(--cov)}.tc i.cty{background:var(--cty)}.tc i.nil{background:var(--nil)}.tc i.kp{background:var(--kp)}
.tc-bar{display:flex;height:.7rem;margin:.25rem 0 .35rem;border-radius:3px;overflow:hidden}.tc .tc-bar i{height:100%;margin:0;border-radius:0}.tc-bar i+i{border-left:1px solid var(--md-default-bg-color)}
.tc-ov td:nth-child(3){width:42%}.tc-ov td:first-child{white-space:nowrap}.md-typeset .tc-mx td:first-child{width:5rem}.md-typeset .tc-mx td>b{font-weight:600}
.md-typeset .tc details{margin:0;padding:0;border:0;border-top:1px solid var(--line);border-radius:0;box-shadow:none;background:none;font-size:inherit;overflow:visible}
.md-typeset .tc details.tc-fold:last-child,.md-typeset .tc details.tc-fold:has(+h3){border-bottom:1px solid var(--line)}.md-typeset .tc details.tc-fold{font-size:.74rem;scroll-margin-top:5.5rem}
.md-typeset .tc summary{margin:0;padding:.75em 2rem .75em 0;border:0;background:none;font-weight:400;min-height:0}.md-typeset .tc summary:hover{background:var(--md-code-bg-color)}
.md-typeset .tc summary::before{display:none}.md-typeset .tc summary::after{top:.75em;right:.4rem}.md-typeset .tc details[open]{padding-bottom:.8em}.md-typeset .tc .tc-fold .tc-fold{margin-left:1rem}.md-typeset .tc th small{font-weight:400}
.md-typeset .tc .tc-test{margin-left:1rem}.tc-test summary{display:flex;flex-wrap:wrap;gap:.1em 1.2em;align-items:baseline}.tc-t{flex:1 1 14rem}.tc-id{flex-basis:100%;color:var(--dim)}.tc-chip{color:var(--dim);white-space:nowrap}
.md-typeset .tc code{padding:0;border:0;box-shadow:none;background:none;font-size:.68rem;overflow-wrap:break-word}
.md-typeset .tc .tc-mx ul,.md-typeset .tc .tc-pair ol,.md-typeset .tc .tc-fold>ul{list-style:none;margin:.4em 0 0;padding:0}.md-typeset .tc .tc-mx li,.md-typeset .tc .tc-pair li,.md-typeset .tc .tc-fold>ul li{margin:0 0 .3em}.tc-key{display:flex;flex-wrap:wrap;gap:.2em 1.6em;font-size:.72rem}.tc-key a{margin-left:auto}
.md-typeset .tc .tc-pair{table-layout:fixed}.md-typeset .tc .tc-pair th{color:var(--dim);font-weight:600}.md-typeset .tc .tc-pair .tc-head th{color:inherit}.md-typeset .tc .tc-pair tr:first-child>*{border-top:0}.md-typeset .tc .tc-pair th:first-child{width:4.6rem}.md-typeset .tc .tc-pair td{overflow-wrap:break-word}.tc-pair .side{color:var(--dim)}.tc-role{font-style:italic}
.md-typeset .tc details.tc-fold>p{margin:.2em 0 .6em}.md-typeset .tc .tc-flat{border-top:1px solid var(--line);padding:.75em 2rem .75em 0}.tc-flat>div{display:flex;flex-wrap:wrap;gap:.1em 1.2em;align-items:baseline}.md-typeset .tc .tc-warn{margin:1em 0;padding:.6em 1em;border-left:4px solid #f57c00;list-style:none}.md-typeset .tc .tc-warn li{margin:.2em 0}
@media(max-width:30rem){.md-typeset .tc .tc-label,.tc-date{white-space:normal}.tc-key a{margin:0}.md-typeset .tc th,.md-typeset .tc td{padding:.6em .55em}.md-typeset .tc .tc-pair th:first-child{width:3.6rem}.md-typeset .tc .tc-two tr{display:grid;grid-template-columns:1fr 1fr}.md-typeset .tc .tc-two tr>*{min-width:0}.md-typeset .tc .tc-two th:first-child{grid-column:1/3;width:auto;padding-bottom:0}.md-typeset .tc .tc-two .tc-head th:first-child{display:none}.md-typeset .tc .tc-two td{border-top:0}.md-typeset .tc .tc-test{margin-left:.4rem}}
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


def write_pages(readings, out, warn):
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
            pages[fork] = stub_page(fork, states[fork])
            if why:
                warn(f"{fork}.json", why)
    # One line for all of them: a run shows ten annotations at most, and a refused file must be among them.
    missing = [f for f in FORKS if states[f] == "missing"]
    if missing:
        warn("", f"no reading for {', '.join(missing)}")
    pages["index"] = overview(held, states)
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
    args = p.parse_args(argv)
    # A file name is the one thing here a pull request picks freely.
    states = write_pages(args.readings, args.out, lambda name, why: print(f"::warning::doc/tests/{re.sub(r'[^A-Za-z0-9_.-]', '?', name)}: {why}"))
    print(f"Wrote {len(states) + 1} pages: {sum(s == 'read' for s in states.values())} with a reading, {sum(s != 'read' for s in states.values())} stubs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
