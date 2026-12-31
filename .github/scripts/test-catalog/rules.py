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

"""The rules every published field must fit. Standard library only, and no knowledge of an environment.

The export applies them before it writes a file, and the osdu-spi pull request check applies them again.
A problem names the field and the rule. It never repeats the refused value.
"""

import hashlib
import json
import re

FORMAT = 1
STATUSES = ("passed", "empty", "failed", "error", "skipped")
RUNS = ("yes", "excluded", "disabled", "setting off", "empty")
VERDICTS = ("covered", "covered but for content type", "sends nothing", "keep")
GROUPS = ("nothing lost", "content type lost", "keep")
REASONS = ("nothing", "content type", "sends no request", "class unread", "no match", "different input", "partition header", "own checks", "reads differ")
ROLES = ("under test", "setup", "read back", "cleanup")
VERBS = ("GET", "PUT", "POST", "PATCH", "DELETE", "HEAD", "OPTIONS")
OTHER_VERBS = VERBS + ("RECEIVE", "SEND", "PUBLISH")  # a queue or a store beside the service
HEADER_STATES = ("set", "blank", "absent")
PARTITION_HEADER = ("sent", "blank", "none")
AGAINST = ("constant", "request value", "caller identity", "another response field", "any 2xx")
FLAGS = ("compares a response with itself", "name contradicts assertion", "retries past errors", "proof in teardown")
PLAIN_CHECKS = ("status", "error code", "reason", "message", "content type", "state read back")
NAMED_CHECKS = ("field", "count", "absence", "header")
CALLERS = ("deploy", "member", "no access", "none", "blank", "unknown")
SEVERITIES = ("high", "medium", "low")
CAPS = {"intent": 200, "weak": 260, "title": 200, "text": 900}
WRONG_LIMIT = 20  # at most 1 checked record in this many may be wrong
SAMPLE = 20
CHECKED_BY = ("AI agent", "person")
REFERENCE = "acceptance"
SOFT = {"check", "against", "record"}  # one check can be written two ways, and a match that failed has no record

NAME = re.compile(r"[A-Za-z0-9_.$#-]{1,200}")
CLASS = re.compile(r"(?=.{1,200}\Z)[A-Za-z0-9_.$#-]+(?: [A-Za-z0-9_.$#-]+)*")  # JUnit reports a class by its display name
SERVICE = re.compile(r"[a-z][a-z0-9-]{1,40}")
VERSION = re.compile(r"\d[\w.+-]{0,40}")
MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
COMMIT = re.compile(r"[0-9a-f]{7,40}")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
ROLE_CALLER = re.compile(r"role [A-Z0-9_]{1,60}")
OTHER_SERVICE = re.compile(r"<[a-z][a-z0-9 _-]{0,40}>")
SEGMENT = re.compile(r"(?:[A-Za-z0-9_.-]|\{[A-Za-z0-9_-]{1,60}\}|:(?=[a-z{]))*")
BEHAVIOR = re.compile(r"\d{3}")
ID_SHAPED = re.compile(r"(?i)[0-9a-f]{8}-?[0-9a-f]{4}-?[0-9a-f]{4}-?[0-9a-f]{4}-?[0-9a-f]{12}|\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{16,}\b")
LONG_NUMBER = re.compile(r"\d{9,}")  # an account or subscription number in a name; test data in a sentence
ADDRESS = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b|[\w.+-]+@[\w-]+\.\w+")
# Endings that are also field names, such as id, are left out: data.id is a path in a response, not a host.
HOST = re.compile(r"(?i)\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|io|dev|app|cloud|azure|ms|local|internal|ai|gov|edu|mil|biz|xyz|corp|lan"
                  r"|(?:co|com|net|org|gov|ac|edu)\.[a-z]{2}|uk|eu|de|fr|nl|ch|se|dk|fi|pl|cz|pt|ca|au|nz|jp|cn|kr|sg|br|mx|za|ru)\b(?!\.\w*\()")
LINK = re.compile(r"(?i)[a-z][a-z0-9+.-]*://|\bwww\.|\]\(|\bmailto:|\bjavascript:")
TOKEN = re.compile(r"(?i:\bbearer\s+[A-Za-z0-9._~+/=-]{8,}|\beyJ[A-Za-z0-9_-]{8,}|\b(?:AccountKey|SharedAccessKey|sig|client_secret|password)\s*=\s*\S{8,})"
                   r"|(?<![A-Za-z0-9])(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|glpat-[\w-]{16,}|xox[a-z]-[\w-]{10,}|(?:AKIA|ASIA)[0-9A-Z]{16}|\w{3}[78]Q~[\w.~-]{20,})")


def stamp(doc):
    body = {k: v for k, v in doc.items() if k != "stamp"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def layout(doc):
    """A reading as its file holds it. Any other layout can show a reviewer one value and carry another."""
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


# --- what has to be checked against source ----------------------------------


def records(doc):
    """{"suite Class.test": test} for every test that holds a record."""
    return {f"{s['name']} {c['name']}.{t['name']}": t for s in doc["suites"] for c in s["classes"] for t in c["tests"] if t["record"]}


def could_stop(doc):
    """{test: its match, or None} for the tests of every class listed as one that could stop."""
    return {f"{s['name']} {c['name']}.{t['name']}": f"{REFERENCE} {c['twin']}.{t['repeat']['twin']}" if t["repeat"]["twin"] else None
            for s in doc["suites"] for c in s["classes"] if c["group"] not in (None, "keep") for t in c["tests"] if t["record"] and t["repeat"]}


def to_check(doc):
    """The records to compare with source: each test that could stop, its match, each covered test
    whose record differs from its match's, and 20 others picked by the file's own content."""
    held, listed = records(doc), could_stop(doc)
    listed = {*listed, *listed.values(), *mismatches(doc)}
    first = [r for r in held if r in listed]
    facts = json.dumps({k: v for k, v in doc.items() if k not in ("stamp", "source_check")}, sort_keys=True, ensure_ascii=False)
    rest = sorted((r for r in held if r not in first), key=lambda r: hashlib.sha256(f"{r}\n{facts}".encode()).hexdigest())
    return first + rest[:SAMPLE]


def checks_beyond(mine, theirs):
    """The checks only the first record makes. A short field path matches one full path it can end."""
    a, b = ({"content type" if c["what"].lower() == "header content-type" else c["what"].lower() for c in r["checks"]} for r in (mine, theirs))

    def same(x, y):
        (kind, _, p), (other, _, q) = x.partition(" "), y.partition(" ")
        return kind == other and kind in ("field", "count", "absence") and (p.endswith(f".{q}") or q.endswith(f".{p}"))

    return {x for x in a - b if len([y for y in b if same(x, y)]) != 1}


def aimed_elsewhere(mine, theirs):
    """The checks both records make, but against something else. A value the test sent is often a constant in it too."""
    a, b = ({c["what"].lower(): "constant" if c["against"] == "request value" else c["against"] for c in r["checks"]} for r in (mine, theirs))
    return {x for x in a.keys() & b.keys() if a[x] != b[x]}


def mismatches(doc):
    """{covered test: what its record and its match's record differ in}."""
    held, out = records(doc), {}
    for suite in doc["suites"]:
        for cls in suite["classes"]:
            for test in cls["tests"]:
                if not test["repeat"] or not test["repeat"]["verdict"].startswith("covered"):
                    continue
                ref = f"{suite['name']} {cls['name']}.{test['name']}"
                match = held.get(f"{REFERENCE} {cls['twin']}.{test['repeat']['twin']}")
                if not test["record"] or not match:
                    out[ref] = {"record"}
                    continue
                mine, theirs = ([c for c in t["record"]["calls"] if c["role"] == "under test"] for t in (test, match))
                views = {
                    "verb": lambda c: c["verb"], "path": lambda c: re.sub(r"\{[^}]*\}", "{}", c["path"]), "caller": lambda c: c["caller"], "status": lambda c: sorted(c["status"]),
                    "parameters": lambda c: sorted(c["query"]), "body": lambda c: sorted(c["body"]), "headers": lambda c: sorted((h["name"].lower(), h["sent"]) for h in c["headers"]),
                    "partition header": lambda c: c["partition"],
                }
                differs = {k for k, view in views.items() if {str(view(c)) for c in mine} != {str(view(c)) for c in theirs}}
                if not differs and [[view(c) for view in views.values()] for c in mine] != [[view(c) for view in views.values()] for c in theirs]:
                    differs = {"calls"}  # each field agrees over all the calls, but not call by call
                extra = checks_beyond(test["record"], match["record"])
                if extra - ({"content type"} if test["repeat"]["verdict"] != "covered" else set()):
                    differs.add("check")
                if aimed_elsewhere(test["record"], match["record"]):
                    differs.add("against")
                if differs:
                    out[ref] = differs
    return out


def group_of(tests):
    """What a class loses, from its tests' verdicts. A test with no verdict, such as a failed one, keeps the class."""
    held = {(t["repeat"] or {}).get("verdict") for t in tests}
    if held <= {"covered", "sends nothing"}:
        return "nothing lost"
    return "content type lost" if held <= {"covered", "sends nothing", "covered but for content type"} else "keep"


class Checker:
    def __init__(self):
        self.problems = []

    def bad(self, where, rule):
        self.problems.append(f"{where}: {rule}")

    def keys(self, value, where, required, optional=()):
        if not isinstance(value, dict):
            self.bad(where, "not an object")
            return False
        if set(required) - set(value):
            self.bad(where, "a field is missing: " + ", ".join(sorted(set(required) - set(value))))
        if set(value) - set(required) - set(optional):
            self.bad(where, "holds a field the format does not have")
        return not set(required) - set(value)

    def items(self, value, where):
        if isinstance(value, list):
            return list(enumerate(value))
        self.bad(where, "not a list")
        return []

    def one_of(self, value, where, allowed):
        if not isinstance(value, str) or value not in allowed:
            self.bad(where, "not on the fixed list")

    def match(self, value, where, pattern, what):
        if not isinstance(value, str) or not pattern.fullmatch(value):
            self.bad(where, f"not {what}")
            return False
        return True

    def name(self, value, where, pattern=NAME, what="a name"):
        if self.match(value, where, pattern, what):
            self.private(value, where)

    def private(self, value, where):
        if any(p.search(value) for p in (ID_SHAPED, LONG_NUMBER, ADDRESS, HOST, TOKEN)):
            self.bad(where, "shaped like an id, an address, a host name or a token")

    def number(self, value, where, kind=int):
        if isinstance(value, bool) or not isinstance(value, (int, float) if kind is float else int) or not 0 <= value < 1e9:
            self.bad(where, "not a number")

    def sentence(self, value, where, cap):
        if not isinstance(value, str) or not value.strip():
            return self.bad(where, "no text")
        if len(value) > CAPS[cap]:
            self.bad(where, f"over {CAPS[cap]} characters")
        if not value.isprintable() or re.search(r"[`~]", value):
            self.bad(where, "a line break, backtick, tilde or control character")
        if LINK.search(value):
            self.bad(where, "a link")
        if ID_SHAPED.search(value) or ADDRESS.search(value) or HOST.search(value):
            self.bad(where, "an id, an address or a host name")
        if TOKEN.search(value):
            self.bad(where, "a token")

    def path(self, value, where):
        if not isinstance(value, str):
            return self.bad(where, "not a path")
        self.private(value, where)
        rest = value
        if value.startswith("<"):
            found = OTHER_SERVICE.match(value)
            if not found:
                return self.bad(where, "not a service name")
            rest = value[found.end():]
            if not rest:
                return None
            if not rest.startswith((" /", " {")):
                return self.bad(where, "not a path")
            rest = rest[1:]
            if re.fullmatch(r"\{[A-Za-z0-9_-]{1,60}\}", rest):
                return None
        if not rest.startswith("/") or not all(SEGMENT.fullmatch(s) for s in rest.split("/")) or len(rest) > 300:
            return self.bad(where, "not a path of words and names in braces")
        return None

    def row_id(self, value, where):
        operation, split, behavior = value.partition(" :: ") if isinstance(value, str) else ("", "", "")
        verb, _, path = operation.partition(" ")
        if not split or verb not in VERBS or not BEHAVIOR.fullmatch(behavior):
            return self.bad(where, "not an operation and a status")
        return self.path(path, where)

    def check_name(self, value, where):
        if value in PLAIN_CHECKS:
            return
        kind, _, name = value.partition(" ") if isinstance(value, str) else ("", "", "")
        if kind not in NAMED_CHECKS:
            return self.bad(where, "not on the fixed list")
        self.name(name, where)

    # --- the document -----------------------------------------------------

    def document(self, doc):
        top = ("format", "service", "reading", "suites", "rows", "findings", "gaps", "source_check", "stamp")
        if not self.keys(doc, "file", top):
            return
        if doc["format"] != FORMAT:
            return self.bad("format", "a version this check does not know")
        self.name(doc["service"], "service", SERVICE, "a service name")
        r = doc["reading"]
        if self.keys(r, "reading", ("date", "cli", "reviewer", "model", "effort")):
            self.match(r["date"], "reading.date", DATE, "a date")
            self.name(r["cli"], "reading.cli", VERSION, "a version")
            for key in ("reviewer", "model", "effort"):
                self.name(r[key], f"reading.{key}", MODEL)
        known = {}
        for i, suite in self.items(doc["suites"], "suites"):
            self.suite(suite, f"suites[{i}]", known)
        for i, suite in enumerate(doc["suites"] if isinstance(doc["suites"], list) else []):
            self.twins(suite, f"suites[{i}]", known)
        seen = set()
        for i, row in self.items(doc["rows"], "rows"):
            where = f"rows[{i}]"
            if not self.keys(row, where, ("id", "documented", "suites")):
                continue
            self.row_id(row["id"], f"{where}.id")
            if str(row["id"]) in seen:
                self.bad(f"{where}.id", "listed twice")
            seen.add(str(row["id"]))
            if not isinstance(row["documented"], bool):
                self.bad(f"{where}.documented", "not true or false")
            if not isinstance(row["suites"], dict):
                self.bad(f"{where}.suites", "not an object")
                continue
            for name, cell in row["suites"].items():
                spot = f"{where}.suites"
                if name not in known:
                    self.bad(spot, "a suite the file does not hold")
                    continue
                if self.keys(cell, spot, ("grade", "tests")):
                    if cell["grade"] is not None and cell["grade"] not in (0, 1, 2, 3):
                        self.bad(f"{spot}.grade", "not a grade")
                    self.cited(cell["tests"], f"{spot}.tests", known[name])
        everything = set().union(*known.values()) if known else set()
        for i, f in self.items(doc["findings"], "findings"):
            where = f"findings[{i}]"
            if self.keys(f, where, ("title", "severity", "suite", "detail", "tests")):
                self.sentence(f["title"], f"{where}.title", "title")
                self.sentence(f["detail"], f"{where}.detail", "text")
                self.one_of(f["severity"], f"{where}.severity", SEVERITIES)
                if f["suite"] and f["suite"] not in known:
                    self.bad(f"{where}.suite", "a suite the file does not hold")
                self.cited(f["tests"], f"{where}.tests", known.get(f["suite"], everything))
        for i, gap in self.items(doc["gaps"], "gaps"):
            where = f"gaps[{i}]"
            if self.keys(gap, where, ("text", "rows")):
                self.sentence(gap["text"], f"{where}.text", "text")
                for j, row in self.items(gap["rows"], f"{where}.rows"):
                    if row not in seen:
                        self.bad(f"{where}.rows[{j}]", "a row the file does not hold")
        h = doc["source_check"]
        if h is not None and self.keys(h, "source_check", ("by", "checked", "wrong", "wrong_verdicts")):
            self.one_of(h["by"], "source_check.by", CHECKED_BY)
            for key in ("checked", "wrong", "wrong_verdicts"):
                self.number(h[key], f"source_check.{key}")
        if not self.problems:
            self.agrees(doc)
        if not self.problems:
            for ref, differs in mismatches(doc).items():
                if differs - SOFT:
                    self.bad(ref, f"called covered, but its record and its match's differ in {', '.join(sorted(differs - SOFT))}")
        if doc["stamp"] != stamp(doc):
            self.bad("stamp", "the file changed after the export")

    def agrees(self, doc):
        """What the file states twice has to agree, since the pages show one and the checks use the other."""
        if len({s["name"] for s in doc["suites"]}) != len(doc["suites"]):
            self.bad("suites", "a suite is listed twice")
        for i, suite in enumerate(doc["suites"]):
            if len({c["name"] for c in suite["classes"]}) != len(suite["classes"]):
                self.bad(f"suites[{i}].classes", "a class is listed twice")
            for j, cls in enumerate(suite["classes"]):
                where, read = f"suites[{i}].classes[{j}]", {}
                if cls["group"] != group_of(cls["tests"]) and (cls["group"] or any(t["repeat"] for t in cls["tests"])):
                    self.bad(f"{where}.group", "not what its tests' verdicts add up to")
                for k, test in enumerate(cls["tests"]):
                    if test["repeat"] and test["repeat"]["verdict"] == "sends nothing" and (
                            not test["record"] or test["record"]["runs"] == "yes" or any(c["role"] == "under test" for c in test["record"]["calls"])):
                        self.bad(f"{where}.tests[{k}]", "called sends nothing, but its record does not say so")
                    # A record is read from the method, so every case of the method that finished holds the same one.
                    if test["record"] and read.setdefault(test["name"], (test["record"], test["repeat"])) != (test["record"], test["repeat"]):
                        self.bad(f"{where}.tests[{k}]", "two cases of one test hold different records")

    def cited(self, tests, where, known):
        for j, test in self.items(tests, where):
            if test not in known:
                self.bad(f"{where}[{j}]", "a test the file does not hold")

    def suite(self, suite, where, known):
        keys = ("name", "commit", "passed", "excluded", "client_map_missing", "unread", "classes")
        if not self.keys(suite, where, keys):
            return
        self.name(suite["name"], f"{where}.name", SERVICE, "a suite name")
        if suite["commit"]:
            self.match(suite["commit"], f"{where}.commit", COMMIT, "a commit")
        if not isinstance(suite["passed"], bool):
            self.bad(f"{where}.passed", "not true or false")
        for key in ("excluded", "unread"):
            for j, name in self.items(suite[key], f"{where}.{key}"):
                plain = name.replace("*", "") if key == "excluded" and isinstance(name, str) else name
                self.name(plain, f"{where}.{key}[{j}]", CLASS)
        if suite["client_map_missing"]:
            self.name(suite["client_map_missing"], f"{where}.client_map_missing", VERSION, "a version")
        held = known.setdefault(str(suite["name"]), set())
        for j, cls in self.items(suite["classes"], f"{where}.classes"):
            spot = f"{where}.classes[{j}]"
            if not self.keys(cls, spot, ("name", "seconds", "twin", "group", "tests")):
                continue
            self.name(cls["name"], f"{spot}.name", CLASS)
            self.number(cls["seconds"], f"{spot}.seconds", float)
            if cls["twin"]:
                self.name(cls["twin"], f"{spot}.twin", CLASS)
            if cls["group"] is not None:
                self.one_of(cls["group"], f"{spot}.group", GROUPS)
            for k, test in self.items(cls["tests"], f"{spot}.tests"):
                self.test(test, f"{spot}.tests[{k}]")
                if isinstance(test, dict):
                    held.add(f"{cls['name']}.{test.get('name')}")

    def twins(self, suite, where, known):
        """A match must be a test of the reference suite, so a renamed test breaks the file."""
        for j, cls in enumerate(suite.get("classes") or [] if isinstance(suite, dict) else []):
            for k, test in enumerate(cls.get("tests") or [] if isinstance(cls, dict) else []):
                repeat = test.get("repeat") if isinstance(test, dict) else None
                if isinstance(repeat, dict) and repeat.get("twin") and f"{cls.get('twin')}.{repeat['twin']}" not in known.get("acceptance", ()):
                    self.bad(f"{where}.classes[{j}].tests[{k}].repeat.twin", "a test the file does not hold")

    def test(self, test, where):
        if not self.keys(test, where, ("name", "case", "status", "seconds", "record", "repeat")):
            return
        self.name(test["name"], f"{where}.name")
        if test["case"] is not None:
            self.number(test["case"], f"{where}.case")
        self.one_of(test["status"], f"{where}.status", STATUSES)
        self.number(test["seconds"], f"{where}.seconds", float)
        if test["status"] in ("failed", "error") and (test["record"] or test["repeat"]):
            self.bad(where, "a failed test carries its status and nothing else")
        if test["record"] is not None:
            self.record(test["record"], f"{where}.record")
        if test["repeat"] is not None and self.keys(test["repeat"], f"{where}.repeat", ("twin", "verdict", "reason", "only_here")):
            r, spot = test["repeat"], f"{where}.repeat"
            if r["twin"]:
                self.name(r["twin"], f"{spot}.twin")
            self.one_of(r["verdict"], f"{spot}.verdict", VERDICTS)
            if str(r["verdict"]).startswith("covered") and not r["twin"]:
                self.bad(f"{spot}.twin", "called covered, but no test is named as its match")
            self.one_of(r["reason"], f"{spot}.reason", REASONS)
            for j, what in self.items(r["only_here"], f"{spot}.only_here"):
                if what != "exact status":  # beside a match that accepts any 2xx
                    self.check_name(what, f"{spot}.only_here[{j}]")

    def record(self, rec, where):
        if not self.keys(rec, where, ("runs", "intent", "weak", "flags", "calls", "checks")):
            return
        self.one_of(rec["runs"], f"{where}.runs", RUNS)
        self.sentence(rec["intent"], f"{where}.intent", "intent")
        if rec["weak"]:
            self.sentence(rec["weak"], f"{where}.weak", "weak")
        for j, flag in self.items(rec["flags"], f"{where}.flags"):
            self.one_of(flag, f"{where}.flags[{j}]", FLAGS)
        for j, check in self.items(rec["checks"], f"{where}.checks"):
            spot = f"{where}.checks[{j}]"
            if self.keys(check, spot, ("what", "against")):
                self.check_name(check["what"], f"{spot}.what")
                self.one_of(check["against"], f"{spot}.against", AGAINST)
        for j, call in self.items(rec["calls"], f"{where}.calls"):
            spot = f"{where}.calls[{j}]"
            if not self.keys(call, spot, ("role", "verb", "path", "query", "headers", "body", "status", "caller", "partition", "grade")):
                continue
            self.one_of(call["role"], f"{spot}.role", ROLES)
            self.one_of(call["verb"], f"{spot}.verb", OTHER_VERBS if str(call["path"]).startswith("<") else VERBS)
            self.path(call["path"], f"{spot}.path")
            for key in ("query", "body"):
                for k, name in self.items(call[key], f"{spot}.{key}"):
                    self.name(name, f"{spot}.{key}[{k}]")
            for k, header in self.items(call["headers"], f"{spot}.headers"):
                if self.keys(header, f"{spot}.headers[{k}]", ("name", "sent")):
                    self.name(header["name"], f"{spot}.headers[{k}].name")
                    self.one_of(header["sent"], f"{spot}.headers[{k}].sent", HEADER_STATES)
            for k, status in self.items(call["status"], f"{spot}.status"):
                if not isinstance(status, int) or not 100 <= status <= 599:
                    self.bad(f"{spot}.status[{k}]", "not an HTTP status")
            if call["caller"] not in CALLERS:
                self.name(call["caller"], f"{spot}.caller", ROLE_CALLER, "on the fixed list")
            if call["role"] == "under test":
                self.one_of(call["partition"], f"{spot}.partition", PARTITION_HEADER)
            elif call["partition"] is not None:
                self.bad(f"{spot}.partition", "only a call under test holds it")
            if call["grade"] is not None and call["grade"] not in (0, 1, 2, 3):
                self.bad(f"{spot}.grade", "not a grade")


def problems(doc, *, publishing=False):
    checker = Checker()
    try:
        checker.document(doc)
    except (TypeError, AttributeError, KeyError, ValueError):
        checker.bad("file", "not in the shape of a reading")
    if publishing and not checker.problems:
        h, needed, held = doc["source_check"], len(to_check(doc)), len(records(doc))
        if not h or not h["checked"]:
            checker.bad("source_check", "no record was checked against source")
        elif not needed <= h["checked"] <= held:
            checker.bad("source_check", f"{needed} to {held} records have to be checked")
        elif h["wrong"] * WRONG_LIMIT > h["checked"]:
            checker.bad("source_check", f"more than 1 in {WRONG_LIMIT} wrong")
        elif h["wrong_verdicts"]:
            checker.bad("source_check", "a verdict in a class that could stop is wrong")
    return checker.problems
