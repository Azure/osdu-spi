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

"""Behavior tests for the test catalog. A made-up reading and local git repositories, no network."""

import datetime
import html.parser
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / ".github" / "scripts" / "test-catalog"
sys.path.insert(0, str(SCRIPTS))
import check  # noqa: E402
import pages  # noqa: E402
import rules  # noqa: E402

TODAY = datetime.date(2026, 6, 15)
TMP = Path(tempfile.mkdtemp(prefix="catalog-"))
ITEM, PARTS = "/api/sample/v1/items/{id}", "/api/sample/v1/items/{id}/parts"


def tearDownModule():
    shutil.rmtree(TMP)


# --- a made-up reading -------------------------------------------------------


def call(verb="GET", path=ITEM, status=200, grade=1, **more):
    return {"role": "under test", "verb": verb, "path": path, "query": [], "headers": [], "body": [], "status": [status],
            "caller": "deploy", "partition": "sent", "grade": grade, **more}


def record(intent, calls, *checks, **more):
    return {"runs": "yes", "intent": intent, "weak": "", "flags": [], "calls": calls, "checks": [{"what": c, "against": "constant"} for c in checks], **more}


def case(name, rec, verdict=None, reason="nothing", twin="", only_here=(), status="passed", number=None):
    repeat = {"twin": twin, "verdict": verdict, "reason": reason, "only_here": list(only_here)} if verdict else None
    return {"name": name, "case": number, "status": status, "seconds": 0.5, "record": rec, "repeat": repeat}


def group(name, tests, kind=None, twin="", seconds=2.0):
    return {"name": name, "seconds": seconds, "twin": twin, "group": kind, "tests": tests}


def suite(name, classes):
    return {"name": name, "commit": "0123abc", "passed": True, "excluded": [], "client_map_missing": "", "unread": [], "classes": classes}


def row(operation, status, documented=True, **cells):
    return {"id": f"{operation} :: {status}", "documented": documented, "suites": {s: {"grade": g, "tests": t} for s, (g, t) in cells.items()}}


def reading(service="partition", sealing=True):
    create = [call("POST", "/api/sample/v1/items", 201, 3, body=["name"]), call(role="read back", partition=None, grade=None)]
    acceptance = suite("acceptance", [
        group("ItemTest", [
            case("getItem", record("An item is returned.", [call(grade=2)], "status", "field id")),
            case("getMissing", record("An unknown item is refused.", [call(status=404)], "status")),
            case("createItem", record("An item is created.", create, "status", "state read back")),
        ]),
        group("PartsTest", [case(f"parts{n}", record(f"Parts page {n} is returned.", [call(path=PARTS, query=["page"])], "status"), number=n) for n in range(22)]),
    ])
    integration = suite("integration", [
        group("TestGetItem", [case("getItem", record("The item comes back.", [call(grade=2)], "status", "field id"), "covered", twin="getItem")], "nothing lost", "ItemTest"),
        group("TestEmpty", [case("doesNothing", record("Nothing is sent.", [], runs="empty"), "sends nothing", "sends no request", status="empty")], "nothing lost", seconds=0.0),
        group("TestMissing", [case("getMissing", record("An unknown item gives 404.", [call(status=404, grade=2)], "status", "content type"),
                                   "covered but for content type", "content type", "getMissing", ["content type"])], "content type lost", "ItemTest"),
        group("TestCreateItem", [
            case("createItem", record("An item is created with a version.", [create[0]], "status", "field version", weak="It never reads the item back."), "keep", "own checks", "createItem", ["field version"]),
            case("createTwice", None, status="failed"),
        ], "keep", "ItemTest"),
    ])
    doc = {
        "format": rules.FORMAT, "service": service,
        "reading": {"date": "2026-06-10", "cli": "1.0.0", "reviewer": "sample", "model": "sample-model", "effort": "high"},
        "suites": [acceptance, integration],
        "rows": [
            row(f"GET {ITEM}", 200, acceptance=(2, ["ItemTest.getItem"]), integration=(2, ["TestGetItem.getItem"])),
            row(f"GET {ITEM}", 404, acceptance=(1, ["ItemTest.getMissing"]), integration=(2, ["TestMissing.getMissing"])),
            row("POST /api/sample/v1/items", 201, acceptance=(3, ["ItemTest.createItem"]), integration=(2, ["TestCreateItem.createItem"])),
            row(f"GET {PARTS}", 200, False, acceptance=(1, ["PartsTest.parts0"])),
            row(f"DELETE {ITEM}", 204),
            row(f"DELETE {ITEM}", 403, acceptance=(None, ["ItemTest.createItem"])),
        ],
        "findings": [{"title": "The created item is never read back", "severity": "medium", "suite": "integration", "detail": "The test trusts the response.", "tests": ["TestCreateItem.createItem"]}],
        "gaps": [{"text": "No test deletes an item.", "rows": [f"DELETE {ITEM} :: 204"]}],
        "source_check": None,
    }
    return sealed(doc) if sealing else {**doc, "stamp": rules.stamp(doc)}


def sealed(doc, checked=None, wrong=0, date=None, wrong_verdicts=0):
    checked = len(rules.to_check(doc)) if checked is None else checked
    doc["source_check"] = {"by": "AI agent", "checked": checked, "wrong": wrong, "wrong_verdicts": wrong_verdicts}
    doc["reading"]["date"] = date or doc["reading"]["date"]
    doc["stamp"] = rules.stamp(doc)
    return doc


class Page(html.parser.HTMLParser):
    """Every element of a page, its text, and its marked counts."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.tags, self.text, self.counts, self.mark = [], "", {}, None
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        held = dict(attrs)
        if tag != "wbr":  # words() adds one wherever a name may break, so hostile text can add its own
            self.tags.append((tag, tuple(sorted(held)), (held.get("href") or "").partition("/tree/")[0].partition("#")[0]))
        self.mark = held.get("data-n")

    def handle_data(self, data):
        self.text += data
        if self.mark:
            self.counts[self.mark], self.mark = data, None


def write(readings):
    out, said = Path(tempfile.mkdtemp(dir=TMP)), []
    states = pages.write_pages(readings, out, lambda name, why: said.append((name, why)))
    return states, said, out


def run(script, *args):
    env = {k: v for k, v in os.environ.items() if k != "GITHUB_STEP_SUMMARY"}
    return subprocess.run([sys.executable, "-I", str(SCRIPTS / script), *map(str, args)], capture_output=True, text=True, env=env)


class Rules(unittest.TestCase):
    def says(self, change):
        doc = reading(sealing=False)
        change(doc)
        return rules.problems({**doc, "stamp": rules.stamp(doc)})

    def test_a_private_value_fits_no_field(self):
        def test(doc):
            return doc["suites"][1]["classes"][0]["tests"][0]

        def calls(doc):
            return test(doc)["record"]["calls"]

        token, guid, bare = "eyJhbGciOiJIUzI1NiJ9.e30.c2lnbmF0dXJl", "123e4567-e89b-12d3-a456-426614174000", "123E4567E89B12D3A456426614174000"
        changes = {
            "test name, token": lambda d: test(d).update(name=token), "test name, id": lambda d: test(d).update(name=guid), "class name, host": lambda d: d["suites"][0]["classes"][1].update(name="prod.example.com"),
            "path, token": lambda d: calls(d)[0].update(path=f"/items/{token}"), "path, host": lambda d: calls(d)[0].update(path="/prod.example.com/items"), "path, id": lambda d: calls(d)[0].update(path=f"/items/{guid}"),
            "other service, id": lambda d: calls(d).append(call(path=f"<store> {{{guid}}}", role="setup", partition=None, grade=None)),
            "other service's name, id": lambda d: calls(d).append(call(path=f"<a{guid}>", role="setup", partition=None, grade=None)),
            "caller, id": lambda d: calls(d)[0].update(caller=f"role {bare}"), "caller, number": lambda d: calls(d)[0].update(caller="role 123456789012"),
            "model, host": lambda d: d["reading"].update(model="tenant.internal"), "model, id": lambda d: d["reading"].update(model=guid), "reviewer, token": lambda d: d["reading"].update(reviewer=token),
            "cli, id": lambda d: d["reading"].update(cli=guid), "client version, id": lambda d: d["suites"][0].update(client_map_missing=guid), "suite name, id": lambda d: d["suites"][0].update(name=f"a{guid}"),
            "service, id": lambda d: d.update(service=f"a{guid}"),
        }
        for what, change in changes.items():
            with self.subTest(what):
                self.assertTrue(any("shaped like an id" in p for p in self.says(change)), self.says(change))
        self.assertEqual(self.says(lambda d: d["reading"].update(cli="2.8.0", model="sample-5.5-20260601")), [])
        self.assertEqual(self.says(lambda d: d["suites"][0].update(client_map_missing="0.27.0-20260601.123456-1")), [])

    def test_hosts_and_credentials_in_text(self):
        def text(value):
            return self.says(lambda d: d["gaps"][0].update(text=f"Checks {value} first."))

        # Put together here so that no credential scanner takes a sample for a real one.
        secrets = ("ghp" + "_" + "a1B2" * 9, "github" + "_pat_" + "a1B2" * 9, "AKIA" + "ABCD2345" * 2, "glpat" + "-" + "a1B2" * 5, "AccountKey" + "=" + "a1B2" * 5, "abc" + "8Q~" + "a1B2" * 8)
        for value in ("prod.example.co.uk", "osdu.example.de", "tenant.example.com.br", "api.example.ai", "node.corp", *secrets):
            with self.subTest(value):
                self.assertTrue(any("gaps[0].text" in p for p in text(value)), text(value))
        for value in ("data.id", "data.count", "legalTagClient.get", "featureFlag.opa.enabled", "dataset--File.Generic", "1500.0", "SampleIT.runTests"):
            with self.subTest(value):
                self.assertEqual(text(value), [])

    def test_covered_names_its_match(self):
        for index in (0, 2):
            self.assertTrue(any("no test is named" in p for p in self.says(lambda d: d["suites"][1]["classes"][index]["tests"][0]["repeat"].update(twin=""))))

    def test_a_check_against_something_else_is_checked_and_shown(self):
        def aim(doc, mine, theirs):
            for held, against in ((doc["suites"][1], mine), (doc["suites"][0], theirs)):
                held["classes"][0]["tests"][0]["record"]["checks"][1]["against"] = against
            return sealed(doc)

        ref = "integration TestGetItem.getItem"
        doc = aim(reading(), "caller identity", "another response field")
        self.assertEqual(rules.problems(doc, publishing=True), [])
        self.assertEqual(rules.mismatches(doc), {ref: {"against"}})
        page = Page(pages.fork_page("partition", doc, pages.tally(doc))).text
        for said in ("field id against caller identity", "field id against another response field", "Compared with something else in the acceptance test: field id"):
            self.assertIn(said, page)
        self.assertEqual(rules.mismatches(aim(reading(), "constant", "request value")), {})

    def test_calls_are_compared_whole(self):
        def pair(mine, theirs):
            def change(doc):
                for held, calls in ((doc["suites"][1], mine), (doc["suites"][0], theirs)):
                    held["classes"][0]["tests"][0]["record"]["calls"] = [call(v, p) for v, p in calls]
            return self.says(change)

        a, b = ("GET", "/a"), ("POST", "/b")
        self.assertEqual(pair([a, b], [a, b]), [])
        for mine, theirs in (([("GET", "/b"), ("POST", "/a")], [a, b]), ([a, a, b], [a, b]), ([b, a], [a, b])):
            self.assertTrue(any("differ in calls" in p for p in pair(mine, theirs)), (mine, theirs))

    def test_a_group_follows_from_its_verdicts(self):
        def kinds(*verdicts):
            return [case(f"t{i}", None, v) for i, v in enumerate(verdicts)]

        self.assertEqual(rules.group_of(kinds("covered", "sends nothing")), "nothing lost")
        self.assertEqual(rules.group_of(kinds("covered", "covered but for content type")), "content type lost")
        self.assertEqual(rules.group_of(kinds("covered", "keep")), "keep")
        self.assertEqual(rules.group_of(kinds("covered", None)), "keep")
        failed = lambda d: d["suites"][1]["classes"][0]["tests"].append(case("broke", None, status="failed"))  # noqa: E731
        for change in (failed, lambda d: d["suites"][1]["classes"][3].update(group="nothing lost"), lambda d: d["suites"][1]["classes"][0].update(group=None)):
            self.assertTrue(any("verdicts add up to" in p for p in self.says(change)))
        self.assertEqual(self.says(lambda d: d["suites"][1]["classes"].append(group("TestBroken", [case("broke", None, status="failed")], "keep"))), [])

    def test_sends_nothing_needs_a_record_that_says_so(self):
        for change in ({"runs": "yes"}, {"calls": [call()]}):
            self.assertTrue(any("does not say so" in p for p in self.says(lambda d: d["suites"][1]["classes"][1]["tests"][0]["record"].update(change))), change)
        self.assertTrue(any("does not say so" in p for p in self.says(lambda d: d["suites"][1]["classes"][1]["tests"][0].update(record=None))))

    def test_the_cases_of_one_test_hold_one_record(self):
        def cases(second, status="passed"):
            def change(doc):
                held = doc["suites"][0]["classes"][0]["tests"]
                held[0]["case"] = 1
                held.insert(0, case("getItem", second, status=status, number=0))
            return change

        self.assertEqual(self.says(cases(record("An item is returned.", [call(grade=2)], "status", "field id"))), [])
        self.assertTrue(any("different records" in p for p in self.says(cases(record("Another.", [call(status=404)], "status")))))
        self.assertEqual(self.says(cases(None, "failed")), [])
        doc = reading()
        cases(None, "failed")(doc)
        self.assertEqual(pages.fork_page("partition", doc, pages.tally(doc)).count("<th>Acceptance<small>"), 3)

    def test_nothing_is_listed_twice(self):
        self.assertTrue(any("class is listed twice" in p for p in self.says(lambda d: d["suites"][0]["classes"].append(d["suites"][0]["classes"][0]))))
        self.assertTrue(any("suite is listed twice" in p for p in self.says(lambda d: d["suites"].append(d["suites"][0]))))


class Pages(unittest.TestCase):
    def test_counts_on_the_pages(self):
        readings = Path(tempfile.mkdtemp(dir=TMP))
        doc = reading()
        self.assertEqual(rules.problems(doc, publishing=True), [])
        (readings / "partition.json").write_text(rules.layout(doc), encoding="utf-8")
        states, _, out = write(readings)
        self.assertEqual({k for k, v in states.items() if v == "read"}, {"partition"})
        self.assertEqual(Page((out / "partition.md").read_text(encoding="utf-8")).counts, {
            "could stop classes": "3", "classes": "4", "group nothing lost classes": "2", "group content type lost classes": "1", "group keep classes": "1",
            "verdict covered": "1", "verdict covered but for content type": "1", "verdict sends nothing": "1", "verdict keep": "1",
            "published": "5", "untested": "1",
            "acceptance tests": "25", "acceptance passed": "25",
            "integration tests": "5", "integration passed": "3", "integration empty": "1", "integration failed": "1",
        })
        over = Page((out / "index.md").read_text(encoding="utf-8"))
        self.assertEqual(over.counts, {f"partition {v}": "1" for v in ("covered", "covered but for content type", "sends nothing", "keep")})
        self.assertIn("2 classes, 2 tests", over.text)
        self.assertIn("No results yet: dataset", over.text)

    def test_a_test_to_keep_is_not_called_a_repeat(self):
        doc = reading()
        self.assertEqual(pages.fork_page("partition", doc, pages.tally(doc)).count("<b>Repeated by"), 2)
        for cls in doc["suites"][1]["classes"]:
            for test in filter(lambda t: t["repeat"], cls["tests"]):
                test["repeat"]["verdict"] = "keep"
        self.assertNotIn("Repeated by", pages.fork_page("partition", doc, pages.tally(doc)))

    def test_idle_tests_share_a_row_only_with_the_same_label(self):
        doc = reading()
        held = doc["suites"][1]["classes"][1]["tests"]
        for name, verdict in (("same", "sends nothing"), ("other", "keep")):
            held.append({**held[0], "name": name, "repeat": {**held[0]["repeat"], "verdict": verdict}})
        page = pages.fork_page("partition", doc, pages.tally(doc))
        self.assertEqual(page.count('class="tc-test tc-flat"'), 2)
        self.assertIn(f'{pages.words(held[0]["name"])}<br>same</span>', page)

    def test_every_link_to_a_class_has_one_to_open(self):
        doc = reading()
        text = pages.fork_page("partition", doc, pages.tally(doc))
        links, ids = re.findall(r'href="#([^"]+)"', text), re.findall(r' id="([^"]+)"', text)
        self.assertGreater(len(links), 5)
        self.assertEqual(set(links) - set(ids), set())
        self.assertEqual(len(ids), len(set(ids)))

    def test_a_bad_file_becomes_a_stub(self):
        good = rules.layout(reading())
        changed, unsealed, wrong, undated = reading(), reading("register", False), sealed(reading("notification"), wrong=9), sealed(reading("legal"), date="2026-13-45")
        changed["suites"][0]["classes"][0]["seconds"] += 1
        nan = reading("file")
        nan["suites"][0]["classes"][0]["seconds"] = float("nan")
        nan["stamp"] = rules.stamp(nan)
        bad = {"dataset": good[: len(good) // 2], "entitlements": "", "file": rules.layout(nan), "indexer": "[" * 200000, "indexer-queue": good, "legal": rules.layout(undated),
               "notification": rules.layout(wrong), "partition": rules.layout(changed), "register": rules.layout(unsealed), "schema": "null", "search": rules.layout({**reading("search"), "suites": 7})}
        readings = Path(tempfile.mkdtemp(dir=TMP))
        for name, text in bad.items():
            (readings / f"{name}.json").write_text(text, encoding="utf-8")
        elsewhere = Path(tempfile.mkdtemp(dir=TMP)) / "secret.json"
        elsewhere.write_text(rules.layout(reading("secret")), encoding="utf-8")
        self.assertIsNone(pages.load(elsewhere, "secret")[1])
        (readings / "secret.json").symlink_to(elsewhere)
        (readings / "storage.json").mkdir()
        states, said, out = write(readings)
        self.assertEqual({k: v for k, v in states.items() if v != "refused"}, {"workflow": "missing"})
        self.assertEqual({n for n, _ in said if n}, {f"{f}.json" for f in pages.FORKS if f != "workflow"})
        self.assertIn(("", "no reading for workflow"), said)
        for fork in pages.FORKS:
            text = (out / f"{fork}.md").read_text(encoding="utf-8")
            self.assertIn(f'data-stub="{"missing" if fork == "workflow" else "refused"}"', text)

    def test_the_script_exits_zero_and_escapes_its_warnings(self):
        readings = Path(tempfile.mkdtemp(dir=TMP))
        (readings / "b\n::error::x.json").write_text("{}", encoding="utf-8")
        for source in (readings, TMP / "nowhere"):
            out = Path(tempfile.mkdtemp(dir=TMP))
            done = run("pages.py", source, out)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(len(list(out.glob("*.md"))), 15)
            self.assertEqual([x for x in done.stdout.splitlines() if x.startswith("::") and not x.startswith("::warning::")], [])

    def test_the_nav_lists_every_page_the_build_writes(self):
        nav = (ROOT / "doc" / "mkdocs.yml").read_text(encoding="utf-8").partition("\nnav:")[2]
        _, _, out = write(TMP / "nowhere")
        self.assertEqual(sorted(re.findall(r"\btests/(\S+\.md)$", nav, re.M)), sorted(p.name for p in out.glob("*.md")))


HOSTILE = ('<script>document.title="x"</script>', '"><img src=x onerror=alert(1)>', "[x](javascript:alert(1))", "https://example.com/a", "</div></details><h1>x</h1>", "' onmouseover='x",
           '--8<-- "index.md"', "{{ config }} {% x %}", "**b** `c` ==m== ~~s~~ :smile: [[w]] [TOC]", "<!-- x", "&lt;b&gt; &#60;b&#62;", "{: onclick=x }", "a@example.com")


def soaked(text):
    """A reading with `text` added wherever a file could hold free text, past the rules."""
    free = {"intent", "weak", "title", "detail", "text", "name", "path", "commit", "model", "severity", "id"}
    listed = {"query", "body", "only_here", "tests", "rows"}

    def walk(value, key=""):
        if isinstance(value, dict):
            return {k: v + text if k == "what" else walk(v, k) for k, v in value.items()}
        if isinstance(value, list):
            return [v + text if key in listed and isinstance(v, str) else walk(v) for v in value]
        return value + text if key in free and isinstance(value, str) and value not in ("acceptance", "integration") else value

    doc = walk(reading())
    for held in doc["suites"]:
        held["client_map_missing"], held["unread"], held["excluded"] = text, [text], [text]
    return doc


class HostileText(unittest.TestCase):
    def test_text_never_becomes_markup(self):
        def page(text):
            doc = soaked(text)
            return pages.fork_page("partition", doc, pages.tally(doc))

        plain = Page(page("plain"))
        self.assertGreater(plain.text.count("plain"), 100)
        for text in HOSTILE:
            with self.subTest(text):
                body = page(text)
                self.assertNotIn(text, body)
                self.assertEqual(Page(body).tags, plain.tags)
                self.assertEqual(Page(body).text.count(text), plain.text.count("plain"))

    def test_the_rules_refuse_it_first(self):
        for text in HOSTILE:
            doc = reading()
            doc["suites"][0]["classes"][0]["name"] += text
            doc["stamp"] = rules.stamp(doc)
            self.assertTrue(any("not a name" in p for p in rules.problems(doc)), text)


class PullRequest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(dir=TMP))
        self.git("init", "-q", "-b", "main")
        self.put("doc/tests/partition.json", rules.layout(reading()))
        self.put(".github/scripts/test-catalog/pages.py", "x = 1\n")
        self.commit()
        self.git("checkout", "-q", "-b", "change")

    def git(self, *args):
        env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.com", *args], check=True, capture_output=True, env=env)

    def put(self, path, text):
        where = self.root / path
        where.parent.mkdir(parents=True, exist_ok=True)
        where.write_text(text, encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")

    def look(self):
        self.commit()
        return check.check(check.Repo(self.root), "main", "HEAD", TODAY)

    def refused(self, says):
        problems, _, _ = self.look()
        self.assertTrue(any(says in f"{p}: {r}" for p, r in problems), problems)

    def passes(self):
        problems, _, said = self.look()
        self.assertEqual(problems, [])
        return "\n".join(said)

    def test_new_reading_passes_and_says_what_changed(self):
        self.put("doc/tests/legal.json", rules.layout(reading("legal")))
        said = self.passes()
        self.assertIn("### legal: first reading, 2026-06-10", said)
        self.assertNotIn("partition", said)

    def test_newer_reading_names_the_verdicts_that_moved(self):
        doc = reading()
        doc["suites"][1]["classes"][0]["tests"][0]["repeat"]["verdict"] = doc["suites"][1]["classes"][0]["group"] = "keep"
        self.put("doc/tests/partition.json", rules.layout(sealed(doc, date="2026-06-14")))
        said = self.passes()
        self.assertIn("2026-06-10 to 2026-06-14", said)
        self.assertIn("covered to keep", said)

    def test_a_change_with_no_reading_passes(self):
        self.put(".github/scripts/test-catalog/pages.py", "x = 2\n")
        self.assertEqual(self.passes(), "")

    def test_reading_removed(self):
        (self.root / "doc/tests/partition.json").unlink()
        self.assertIn("### partition: removed", self.passes())

    def test_changed_after_the_export(self):
        doc = reading("legal")
        doc["suites"][0]["classes"][0]["seconds"] += 1
        self.put("doc/tests/legal.json", rules.layout(doc))
        self.refused("changed after the export")

    def test_dates(self):
        self.put("doc/tests/partition.json", rules.layout(sealed(reading(), date="2026-06-09")))
        self.refused("older than the reading it replaces")
        self.put("doc/tests/partition.json", rules.layout(sealed(reading(), date="2027-06-15")))
        self.refused("in the future")

    def test_source_check(self):
        needed, held = len(rules.to_check(reading())), len(rules.records(reading()))
        self.assertLess(needed, held)
        for checked, wrong, verdicts, says in ((needed, needed // 20 + 1, 0, "more than 1 in 20 wrong"), (needed - 1, 0, 0, "have to be checked"), (held + 1, 0, 0, "have to be checked"),
                                               (0, 0, 0, "no record was checked"), (needed, 0, 1, "a class that could stop is wrong")):
            with self.subTest(says):
                self.put("doc/tests/legal.json", rules.layout(sealed(reading("legal"), checked, wrong, wrong_verdicts=verdicts)))
                self.refused(says)
        self.put("doc/tests/legal.json", rules.layout(reading("legal", False)))
        self.refused("no record was checked")

    def test_what_has_to_be_checked_against_source(self):
        doc = reading(sealing=False)
        listed = rules.to_check(doc)
        self.assertEqual(set(listed[:5]), {"integration TestGetItem.getItem", "integration TestEmpty.doesNothing", "integration TestMissing.getMissing",
                                           "acceptance ItemTest.getItem", "acceptance ItemTest.getMissing"})
        self.assertEqual(len(set(listed)), 25)
        self.assertEqual(rules.to_check(sealed(doc)), listed)

    def test_reading_with_any_other_file(self):
        for path in (".github/scripts/test-catalog/pages.py", ".github/workflows/new.yml", "doc/mkdocs.yml", "README.md"):
            with self.subTest(path):
                self.git("reset", "-q", "--hard", "main")
                self.put("doc/tests/legal.json", rules.layout(reading("legal")))
                self.put(path, "changed\n")
                self.refused("can change nothing else")
        self.git("reset", "-q", "--hard", "main")
        self.put("doc/tests/legal.json", rules.layout(reading("legal")))
        self.git("mv", ".github/scripts/test-catalog/pages.py", "pages.py")
        self.refused("can change nothing else")

    def test_a_published_reading_that_a_newer_rule_refuses(self):
        self.git("checkout", "-q", "main")
        self.put("doc/tests/partition.json", rules.layout({**reading(), "format": 0}))
        self.commit()
        self.git("checkout", "-q", "-B", "change")
        self.put("doc/tests/legal.json", rules.layout(reading("legal")))
        problems, warnings, _ = self.look()
        self.assertEqual(problems, [])
        self.assertEqual(warnings, [("doc/tests/partition.json", "format: a version this check does not know")])

    def test_covered_beside_a_record_that_sends_something_else(self):
        cases = {"verb": {"verb": "PATCH"}, "path": {"path": "/elsewhere"}, "caller": {"caller": "no access"}, "status": {"status": [418]}, "parameters": {"query": ["extra"]},
                 "body": {"body": ["extra"]}, "headers": {"headers": [{"name": "x-extra", "sent": "set"}]}, "partition header": {"partition": "none"}}
        for what, change in cases.items():
            with self.subTest(what):
                doc = reading("legal", False)
                doc["suites"][1]["classes"][0]["tests"][0]["record"]["calls"][0].update(change)
                self.put("doc/tests/legal.json", rules.layout(sealed(doc)))
                self.refused(f"differ in {what}")
        doc = reading("legal", False)
        doc["suites"][1]["classes"][0]["tests"][0]["record"]["checks"].append({"what": "field planted", "against": "constant"})
        self.put("doc/tests/legal.json", rules.layout(sealed(doc)))
        self.assertIn("- `integration TestGetItem.getItem`: check", self.passes())

    def test_file_in_the_wrong_place(self):
        self.put("doc/tests/storage.json", rules.layout(reading("legal")))
        self.refused("another fork's reading")
        for path in ("doc/tests/notes.md", "doc/tests/more/legal.json", "doc/tests/core-lib-azure.json"):
            self.put(path, "{}")
        problems, _, _ = self.look()
        self.assertEqual(sum(r == "not a fork's reading" for _, r in problems), 3)
        self.put("doc/src/tests/partition.md", "<script></script>")
        self.refused("nothing in it is committed")

    def test_links_in_place_of_files(self):
        (self.root / "doc/tests/legal.json").symlink_to("partition.json")
        self.refused("legal.json: not a plain file")
        self.git("rm", "-q", "-r", "doc/tests")
        (self.root / "doc").mkdir(exist_ok=True)
        (self.root / "doc/tests").symlink_to("../elsewhere")
        self.refused("doc/tests: not a fork's reading")

    def test_layout_that_hides_a_second_value(self):
        self.put("doc/tests/legal.json", rules.layout(reading("legal")).replace('"format": 1,', '"format": 2,\n "format": 1,', 1))
        self.refused("the layout is not the one the export writes")

    def test_a_refused_value_is_never_printed(self):
        doc = reading("legal")
        doc["gaps"] = [{"text": "See https://planted.example.com/x for it.", "rows": []}]
        doc["stamp"] = rules.stamp(doc)
        self.put("doc/tests/legal.json", rules.layout(doc))
        self.put("doc/tests/%0A::error::planted.json", "{}")
        self.commit()
        done = run("check.py", "--base", "main", "--repo", self.root)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertNotIn("planted.example", done.stdout + done.stderr)
        self.assertTrue(all(x.startswith(("::error::doc/tests/", "Refused: ")) and "::" not in x[9:] for x in done.stdout.splitlines()), done.stdout)

    def test_a_ref_that_is_an_option(self):
        with self.assertRaises(subprocess.CalledProcessError):
            check.check(check.Repo(self.root), "--all", "HEAD", TODAY)


if __name__ == "__main__":
    unittest.main()
