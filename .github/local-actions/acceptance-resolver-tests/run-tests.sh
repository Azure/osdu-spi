#!/usr/bin/env bash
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

#
# Fixture harness for the acceptance resolver engine.
#
# Drives the closed source vocabulary, the resolution precedence, both modes,
# every typed failure category, and the determinism gate against fixture
# facts envelopes. No cluster, no Azure calls. Fails fast: the first broken
# assertion stops the run with a non-zero exit.
#
# Usage:
#   ./run-tests.sh

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENGINE="$HERE/../../actions/acceptance-resolver/resolve.py"
SCHEMA="$HERE/../../actions/acceptance-resolver/service-descriptor.schema.json"
FIXTURES="$HERE/fixtures"
FACTS="$FIXTURES/info.json"
FACTS_TODAY="$FIXTURES/info-today.json"
DESCRIPTOR="$FIXTURES/service.yaml"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

note()  { printf '\n== %s\n' "$*"; }
die()   { printf 'FAIL: %s\n' "$*" >&2; exit 1; }
ok()    { printf 'ok: %s\n' "$*"; }

engine() { python3 "$ENGINE" "$@"; }

report_field() {
  python3 -c "import json,sys; print(eval(sys.argv[2], {'r': json.load(open(sys.argv[1]))}))" "$1" "$2"
}

env_value() {
  local file="$1" name="$2"
  grep "^${name}=" "$file" | head -1 | cut -d= -f2-
}

SECRETS="$TMP/secrets.json"
cat > "$SECRETS" <<'EOF'
{"demo-client-secret": "s3cret-value", "app-sp-password": "p4ssword-value"}
EOF

# Runs the engine expecting a typed failure: exit code, a stderr fragment,
# and the error code recorded in the report.
expect_fail() {
  local desc="$1" want_rc="$2" want_msg="$3" want_code="$4"
  shift 4
  local rc=0 stderr_file="$TMP/stderr.txt" report="$TMP/fail-report.json"
  rm -f "$report"
  "$@" --report "$report" >/dev/null 2>"$stderr_file" || rc=$?
  [ "$rc" -eq "$want_rc" ] || die "$desc: expected exit $want_rc, got $rc"
  grep -qF "$want_msg" "$stderr_file" || die "$desc: stderr does not name '$want_msg'"
  [ "$(report_field "$report" "r['error']['code']")" = "$want_code" ] \
    || die "$desc: expected error code $want_code"
  ok "$desc"
}

# Writes a descriptor variant: copies the fixture and applies one text substitution.
variant() {
  local out="$1" old="$2" new="$3"
  python3 - "$DESCRIPTOR" "$out" "$old" "$new" <<'PY'
import sys
src, out, old, new = sys.argv[1:5]
text = open(src).read()
assert old in text, f"{old!r} not found in fixture descriptor"
open(out, "w").write(text.replace(old, new))
PY
}


note "bind: happy path resolves every source kind"
ENV1="$TMP/happy.env"
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$ENV1" --secrets "$SECRETS" --report "$TMP/happy.json" >/dev/null 2>&1 \
  || die "happy path bind failed"
[ "$(env_value "$ENV1" DEMO_BASE_URL)" = "https://osdu.spi.example.com/api/demo/v1/" ] \
  || die "gateway suffix: expected trailing slash stripped then suffix appended"
[ "$(env_value "$ENV1" DEMO_TENANT)" = "opendes" ] || die "partition must be the primary entry"
[ "$(env_value "$ENV1" LEGAL_TAG)" = "opendes-public-usa-dataset-1" ] \
  || die "legalTag must read the primary partition's legal_tag"
[ "$(env_value "$ENV1" ENTITLEMENTS_DOMAIN)" = "dataservices.energy" ] \
  || die "domain must read entitlements_domain"
[ "$(env_value "$ENV1" TEST_OPENID_PROVIDER_URL)" = "https://login.microsoftonline.com/11111111-2222-3333-4444-555555555555/v2.0" ] \
  || die "openid must read azure.openid_issuer"
[ "$(env_value "$ENV1" CLIENT_TENANT)" = "11111111-2222-3333-4444-555555555555" ] \
  || die "tenant must read azure.tenant_id"
[ "$(env_value "$ENV1" VENDOR)" = "azure" ] || die "static value lost"
[ "$(env_value "$ENV1" SEARCH_URL)" = "https://osdu.spi.example.com/api/demo/v1/search" ] \
  || die "template must render from the resolved map"
[ "$(env_value "$ENV1" TESTER_TOKEN)" = "tok-123" ] || die "user source must read the caller env"
[ "$(env_value "$ENV1" RETRY_COUNT)" = "3" ] || die "declared default lost"
[ "$(env_value "$ENV1" CLIENT_SECRET)" = "s3cret-value" ] || die "keyvault: source lost"
[ "$(env_value "$ENV1" SP_PASSWORD)" = "p4ssword-value" ] || die "keyVaultBindings lost"
[ "$(report_field "$TMP/happy.json" "len(r['missing'])")" = "0" ] || die "happy path reports missing"
ok "all twelve bindings resolved"

note "run: happy path succeeds and reports the contract"
touch "$TMP/run.env" && chmod 644 "$TMP/run.env"
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$TMP/run.env" --secrets "$SECRETS" --report "$TMP/run.json" >/dev/null 2>&1 \
  || die "happy path run failed"
MODE="$(python3 -c "import os,sys; print(oct(os.stat(sys.argv[1]).st_mode & 0o777))" "$TMP/run.env")"
[ "$MODE" = "0o600" ] || die "env file must be owner-only even over a loose pre-existing file, got $MODE"
ok "env file is 0600"
[ "$(report_field "$TMP/run.json" "r['contract']['test_dir']")" = "demo-acceptance-test" ] || die "test_dir wrong"
[ "$(report_field "$TMP/run.json" "r['contract']['maven_arguments']")" = "['verify', '-DskipTests=false']" ] \
  || die "maven argv tokens wrong"
[ "$(report_field "$TMP/run.json" "r['contract']['timeout_minutes']")" = "30" ] || die "timeout wrong"
[ "$(report_field "$TMP/run.json" "r['contract']['requires']['loads']")" = "['reference-data']" ] || die "requires.loads wrong"
[ "$(report_field "$TMP/run.json" "r['contract']['dependencies']")" = "['entitlements']" ] || die "dependencies wrong"
[ "$(report_field "$TMP/run.json" "r['key_vault']['vault']")" = "kv-spi-demo" ] || die "vault name wrong"
[ "$(report_field "$TMP/run.json" "sorted(r['key_vault']['secret_names'])")" = "['app-sp-password', 'demo-client-secret']" ] \
  || die "secret names wrong"
ok "contract fields reported"

note "determinism: same inputs, byte-identical env file"
ENV2="$TMP/happy2.env"
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$ENV2" --secrets "$SECRETS" >/dev/null 2>&1
cmp -s "$ENV1" "$ENV2" || die "two identical runs produced different env files"
ok "byte-identical"

note "precedence: explicit process env wins verbatim, no suffix appended"
ENV3="$TMP/override.env"
DEMO_BASE_URL="http://localhost:8080" TESTER_TOKEN="tok-123" engine --mode bind \
  --descriptor "$DESCRIPTOR" --facts "$FACTS" --env-file "$ENV3" --secrets "$SECRETS" >/dev/null 2>&1
[ "$(env_value "$ENV3" DEMO_BASE_URL)" = "http://localhost:8080" ] \
  || die "explicit env must win verbatim (no suffix)"
[ "$(env_value "$ENV3" SEARCH_URL)" = "http://localhost:8080search" ] \
  || die "template must render from the overridden value"
ok "explicit env wins"

note "missing facts (today's envelope): bind warns and still writes"
ENV4="$TMP/today.env"
RC=0
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS_TODAY" \
  --env-file "$ENV4" --secrets "$SECRETS" --report "$TMP/today.json" >/dev/null 2>"$TMP/today-err.txt" || RC=$?
[ "$RC" -eq 0 ] || die "bind must exit 0 on missing facts"
grep -q "TEST_OPENID_PROVIDER_URL" "$TMP/today-err.txt" || die "bind must warn about the openid binding"
grep -q "LEGAL_TAG" "$TMP/today-err.txt" || die "bind must warn about the legalTag binding"
grep -q "ENTITLEMENTS_DOMAIN" "$TMP/today-err.txt" || die "bind must warn about the domain binding"
grep -q "^DEMO_TENANT=" "$ENV4" || die "resolvable bindings must still be written"
grep -q "^TEST_OPENID_PROVIDER_URL=" "$ENV4" && die "unresolved binding must be omitted, not empty"
grep -q "^ENTITLEMENTS_DOMAIN=" "$ENV4" && die "empty domain fact must be omitted, not written empty"
[ "$(report_field "$TMP/today.json" "len(r['missing'])")" = "3" ] || die "expected exactly 3 missing"
ok "bind warns, writes, reports"

note "missing facts (today's envelope): run refuses with a typed reason"
RC=0
echo "STALE=from-an-earlier-run" > "$TMP/refused.env"
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$DESCRIPTOR" --facts "$FACTS_TODAY" \
  --env-file "$TMP/refused.env" --secrets "$SECRETS" --report "$TMP/refused.json" >/dev/null 2>"$TMP/refused-err.txt" || RC=$?
[ "$RC" -eq 3 ] || die "run must exit 3 on missing facts, got $RC"
[ ! -e "$TMP/refused.env" ] || die "refusal must remove a stale env file, not leave it for the caller"
grep -q "LEGAL_TAG" "$TMP/refused-err.txt" || die "refusal must name the unresolved binding"
grep -q "ENTITLEMENTS_DOMAIN" "$TMP/refused-err.txt" || die "refusal must name the empty domain binding"
[ "$(report_field "$TMP/refused.json" "r['error']['category']")" = "env-not-ready" ] || die "wrong error category"
ok "typed env-not-ready refusal"

note "domain: a declared default is accepted when entitlements_domain is empty"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['entitlements_domain'] = ''
json.dump(facts, open('$TMP/facts-domain-empty.json', 'w'))
"
variant "$TMP/domain-default.yaml" "{ source: domain }" \
  "{ source: domain, default: default.energy }"
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$TMP/domain-default.yaml" \
  --facts "$TMP/facts-domain-empty.json" --env-file "$TMP/domain-default.env" \
  --secrets "$SECRETS" >/dev/null 2>&1 || die "domain default must satisfy run mode"
[ "$(env_value "$TMP/domain-default.env" ENTITLEMENTS_DOMAIN)" = "default.energy" ] \
  || die "domain default was not used"
ok "domain accepts a default"

note "present-but-empty fact values are missing facts, never empty env vars"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['azure']['openid_issuer'] = ''
facts['partitions'][0]['legal_tag'] = '   '
json.dump(facts, open('$TMP/facts-empty.json', 'w'))
"
RC=0
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-empty.json" \
  --env-file "$TMP/empty.env" --secrets "$SECRETS" --report "$TMP/empty.json" >/dev/null 2>&1 || RC=$?
[ "$RC" -eq 0 ] || die "bind must exit 0 on empty fact values"
grep -q "^TEST_OPENID_PROVIDER_URL=" "$TMP/empty.env" && die "empty openid fact must be omitted, not written empty"
grep -q "^LEGAL_TAG=" "$TMP/empty.env" && die "whitespace legalTag fact must be omitted, not written blank"
[ "$(report_field "$TMP/empty.json" "len(r['missing'])")" = "2" ] || die "empty facts must report as missing"
RC=0
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$DESCRIPTOR" --facts "$TMP/facts-empty.json" \
  --env-file "$TMP/empty2.env" --secrets "$SECRETS" >/dev/null 2>&1 || RC=$?
[ "$RC" -eq 3 ] || die "run must refuse empty fact values with exit 3, got $RC"
ok "empty fact value == missing fact"

note "missing secrets: bind warns, run refuses"
RC=0
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$TMP/nosec.env" >/dev/null 2>"$TMP/nosec-err.txt" || RC=$?
[ "$RC" -eq 0 ] || die "bind without secrets must still exit 0"
grep -q "demo-client-secret" "$TMP/nosec-err.txt" || die "bind must name the unsupplied secret"
RC=0
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$TMP/nosec2.env" >/dev/null 2>&1 || RC=$?
[ "$RC" -eq 3 ] || die "run without secrets must exit 3, got $RC"
ok "secrets follow the same two-audience rule"

note "parser: quoted scalars may carry '#'; inline comments still strip"
variant "$TMP/quoted-hash.yaml" "archetype: java-maven-azure }" \
  'archetype: java-maven-azure, description: "demo # service" }'
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$TMP/quoted-hash.yaml" --facts "$FACTS" \
  --env-file "$TMP/qh.env" --secrets "$SECRETS" >/dev/null 2>&1 \
  || die "a quoted scalar containing ' # ' must parse"
[ "$(env_value "$TMP/qh.env" VENDOR)" = "azure" ] || die "quoted '#' corrupted the parse"
variant "$TMP/inline-comment.yaml" "timeoutMinutes: 30" "timeoutMinutes: 30 # generous cap"
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$TMP/inline-comment.yaml" --facts "$FACTS" \
  --env-file "$TMP/ic.env" --secrets "$SECRETS" --report "$TMP/ic.json" >/dev/null 2>&1 \
  || die "an inline comment must still strip"
[ "$(report_field "$TMP/ic.json" "r['contract']['timeout_minutes']")" = "30" ] \
  || die "inline comment leaked into the value"
ok "quote-aware comment stripping"

note "halt: an unterminated quote is a typed refusal, never a plain string"
variant "$TMP/bad-quote.yaml" "path: demo-acceptance-test" 'path: "demo-acceptance-test'
expect_fail "unterminated quote" 2 "quote" "DESCRIPTOR_INVALID" \
  engine --mode bind --descriptor "$TMP/bad-quote.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "infra: a symlink env-file destination is refused"
: > "$TMP/symlink-target"
ln -s "$TMP/symlink-target" "$TMP/link.env"
expect_fail "symlink env file" 4 "symlink" "ENV_FILE_SYMLINK" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$TMP/link.env" --secrets "$SECRETS"
[ -s "$TMP/symlink-target" ] && die "no secret value may reach the symlink target"
ok "symlink target untouched"

note "infra: a control character in a published fact is refused, not stripped"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['base_url'] = facts['base_url'] + '\n'
json.dump(facts, open('$TMP/facts-ctrl.json', 'w'))
"
expect_fail "control char fact" 4 "control character" "UNSAFE_VALUE" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-ctrl.json" --env-file "$TMP/x.env"

note "infra: the report-exposed vault name is held to the printable-fact rule"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['azure']['keyvault'] = 'kv-spi\tdemo'
json.dump(facts, open('$TMP/facts-vault-ctrl.json', 'w'))
"
expect_fail "control char vault name" 4 "keyvault" "UNSAFE_VALUE" \
  engine --mode bind --descriptor "$DESCRIPTOR" \
  --facts "$TMP/facts-vault-ctrl.json" --env-file "$TMP/x.env" --secrets "$SECRETS"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['azure']['keyvault'] = '  kv-spi-demo  '
json.dump(facts, open('$TMP/facts-vault-pad.json', 'w'))
"
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$DESCRIPTOR" \
  --facts "$TMP/facts-vault-pad.json" --env-file "$TMP/vault.env" --secrets "$SECRETS" \
  --report "$TMP/vault.json" >/dev/null 2>&1 || die "padded vault name must still resolve"
[ "$(report_field "$TMP/vault.json" "r['key_vault']['vault']")" = "kv-spi-demo" ] \
  || die "vault name must be stripped in the report"
ok "vault name validated and normalized"

note "env-not-ready: an unpublished azure.keyvault names the root cause, never an empty fetch"
python3 -c "
import json
facts = json.load(open('$FACTS'))
del facts['azure']['keyvault']
json.dump(facts, open('$TMP/facts-no-vault.json', 'w'))
"
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$DESCRIPTOR" \
  --facts "$TMP/facts-no-vault.json" --env-file "$TMP/no-vault.env" \
  --report "$TMP/no-vault.json" >/dev/null 2>&1 || die "bind must stay 0 without a vault fact"
[ "$(report_field "$TMP/no-vault.json" "r['key_vault']['vault']")" = "" ] \
  || die "unpublished vault must be empty in the report, not invented"
report_field "$TMP/no-vault.json" \
  "next(m['reason'] for m in r['missing'] if m['name'] == 'SP_PASSWORD')" \
  | grep -q "publish no azure.keyvault" \
  || die "secret miss must name the unpublished vault fact as the root cause"
RC=0
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$DESCRIPTOR" \
  --facts "$TMP/facts-no-vault.json" --env-file "$TMP/no-vault-run.env" \
  >/dev/null 2>&1 || RC=$?
[ "$RC" -eq 3 ] || die "run must refuse env-not-ready without the vault fact, got $RC"
ok "unpublished vault fact is a typed env-not-ready"

note "infra: a published fact with the wrong type is a contract failure, not unseeded"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['base_url'] = 12345
json.dump(facts, open('$TMP/facts-badtype.json', 'w'))
"
expect_fail "wrong-typed fact" 4 "not a string" "FACTS_INVALID" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-badtype.json" --env-file "$TMP/x.env"

note "infra: a non-boolean primary marker is a contract failure, never selected"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['partitions'][0]['primary'] = 'false'
json.dump(facts, open('$TMP/facts-badprimary.json', 'w'))
"
expect_fail "non-boolean primary" 4 "primary" "FACTS_INVALID" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-badprimary.json" --env-file "$TMP/x.env"

note "infra: a wrong-shaped facts ancestor is a contract failure, not unseeded"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['azure'] = []
json.dump(facts, open('$TMP/facts-badazure.json', 'w'))
"
expect_fail "wrong-shaped ancestor" 4 "not a mapping" "FACTS_INVALID" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-badazure.json" --env-file "$TMP/x.env"

note "infra: a non-mapping partition entry is a contract failure, never skipped"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['partitions'].insert(0, 'oops')
json.dump(facts, open('$TMP/facts-badentry.json', 'w'))
"
expect_fail "non-mapping partition entry" 4 "partitions[]" "FACTS_INVALID" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-badentry.json" --env-file "$TMP/x.env"

note "infra: two primary partitions is a contract failure, never first-wins"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['partitions'][1]['primary'] = True
json.dump(facts, open('$TMP/facts-twoprimary.json', 'w'))
"
expect_fail "duplicate primary" 4 "more than one primary" "FACTS_INVALID" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-twoprimary.json" --env-file "$TMP/x.env"

note "infra: an unencodable resolved value is typed, never a traceback"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['base_url'] = facts['base_url'] + '\ud800'
json.dump(facts, open('$TMP/facts-surrogate.json', 'w'))
"
expect_fail "unpaired surrogate" 4 "UTF-8" "UNSAFE_VALUE" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-surrogate.json" --env-file "$TMP/x.env"

note "infra: an unwritable env-file destination is a typed failure"
expect_fail "unwritable env file" 4 "OUTPUT_UNWRITABLE" "OUTPUT_UNWRITABLE" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$TMP/no-such-dir/out.env" --secrets "$SECRETS"

note "usage: --report and --env-file must name different paths"
RC=0
engine --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$TMP/same.out" --report "$TMP/same.out" --secrets "$SECRETS" \
  >/dev/null 2>"$TMP/same-err.txt" || RC=$?
[ "$RC" -eq 2 ] || die "identical output paths must exit 2, got $RC"
grep -q "different paths" "$TMP/same-err.txt" || die "usage error must name the collision"
ok "output collision refused"

note "usage: an output must never alias an input file"
RC=0
engine --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$FACTS" --secrets "$SECRETS" >/dev/null 2>"$TMP/alias-err.txt" || RC=$?
[ "$RC" -eq 2 ] || die "an output aliasing an input must exit 2, got $RC"
grep -q -- "--facts" "$TMP/alias-err.txt" || die "usage error must name the aliased input"
[ -s "$FACTS" ] || die "the facts fixture must survive untouched"
ok "input-aliasing output refused"

note "infra: a facts file that is not UTF-8 is a typed failure, never a traceback"
printf '\xff\xfe{}' > "$TMP/facts-not-utf8.json"
expect_fail "non-UTF-8 facts" 4 "facts-not-utf8" "FACTS_UNREADABLE" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-not-utf8.json" \
  --env-file "$TMP/x.env"

note "halt: a malformed template placeholder is rejected, not passed through"
variant "$TMP/bad-placeholder.yaml" 'value: "${DEMO_BASE_URL}search"' \
  'value: "${DEMO_BASE_URL}${BAD-NAME}search"'
expect_fail "malformed placeholder" 2 "malformed" "DESCRIPTOR_INVALID" \
  engine --mode bind --descriptor "$TMP/bad-placeholder.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: a value beyond the schema's 240-character maximum is rejected"
variant "$TMP/long-value.yaml" "value: azure }" "value: $(python3 -c 'print("x"*241)') }"
expect_fail "value too long" 2 "240" "DESCRIPTOR_INVALID" \
  engine --mode bind --descriptor "$TMP/long-value.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: escape syntax inside a quoted scalar is refused, never misread"
variant "$TMP/bad-escape.yaml" "path: demo-acceptance-test" "path: 'demo''s-test'"
expect_fail "quoted escape" 2 "escape" "DESCRIPTOR_INVALID" \
  engine --mode bind --descriptor "$TMP/bad-escape.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: a description beyond the schema's 200-character maximum is rejected"
variant "$TMP/long-desc.yaml" "archetype: java-maven-azure }" \
  "archetype: java-maven-azure, description: $(python3 -c 'print("x"*201)') }"
expect_fail "description too long" 2 "description" "DESCRIPTOR_INVALID" \
  engine --mode bind --descriptor "$TMP/long-desc.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: unknown source kind exits 2 naming the key"
variant "$TMP/bad-source.yaml" "{ source: partition }" "{ source: cosmos }"
expect_fail "unknown source" 2 "bindings.DEMO_TENANT.source 'cosmos'" "UNKNOWN_SOURCE" \
  engine --mode bind --descriptor "$TMP/bad-source.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: unknown descriptor key exits 2 naming the key"
variant "$TMP/bad-key.yaml" "timeoutMinutes: 30" "retries: 5"
expect_fail "unknown key" 2 "descriptor.tests.acceptance.retries" "UNKNOWN_KEY" \
  engine --mode bind --descriptor "$TMP/bad-key.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: reserved environment names are rejected"
variant "$TMP/reserved1.yaml" "CLIENT_TENANT" "GITHUB_TENANT"
expect_fail "reserved prefix GITHUB_" 2 "GITHUB_TENANT" "RESERVED_ENV_NAME" \
  engine --mode bind --descriptor "$TMP/reserved1.yaml" --facts "$FACTS" --env-file "$TMP/x.env"
variant "$TMP/reserved2.yaml" "CLIENT_TENANT" "AZURE_CLIENT_ID"
expect_fail "reserved name AZURE_CLIENT_ID" 2 "AZURE_CLIENT_ID" "RESERVED_ENV_NAME" \
  engine --mode bind --descriptor "$TMP/reserved2.yaml" --facts "$FACTS" --env-file "$TMP/x.env"
variant "$TMP/reserved3.yaml" "CLIENT_TENANT" "SPI_STACK_POINTER"
expect_fail "reserved prefix SPI_STACK_" 2 "SPI_STACK_POINTER" "RESERVED_ENV_NAME" \
  engine --mode bind --descriptor "$TMP/reserved3.yaml" --facts "$FACTS" --env-file "$TMP/x.env"
variant "$TMP/reserved4.yaml" "VENDOR: {" "RESOLVER_MODE: {"
expect_fail "reserved prefix RESOLVER_" 2 "RESOLVER_MODE" "RESERVED_ENV_NAME" \
  engine --mode bind --descriptor "$TMP/reserved4.yaml" --facts "$FACTS" --env-file "$TMP/x.env"
variant "$TMP/reserved5.yaml" "VENDOR: {" "USER: {"
expect_fail "reserved ambient name USER" 2 "USER" "RESERVED_ENV_NAME" \
  engine --mode bind --descriptor "$TMP/reserved5.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: a tab anywhere in a line is rejected, not only in the indent"
variant "$TMP/tab-value.yaml" "path: demo-acceptance-test" $'path:\tdemo-acceptance-test'
expect_fail "tab after key" 2 "tab" "DESCRIPTOR_INVALID" \
  engine --mode bind --descriptor "$TMP/tab-value.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: a Maven argument is one argv token, never a shell string"
variant "$TMP/bad-maven.yaml" "[verify, -DskipTests=false]" '["verify -DskipTests=false"]'
expect_fail "maven shell string" 2 "mavenArguments[0]" "DESCRIPTOR_INVALID" \
  engine --mode bind --descriptor "$TMP/bad-maven.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: unsupported schemaVersion"
variant "$TMP/bad-version.yaml" "schemaVersion: 3" "schemaVersion: 2"
expect_fail "schemaVersion 2" 2 "schemaVersion" "UNSUPPORTED_SCHEMA_VERSION" \
  engine --mode bind --descriptor "$TMP/bad-version.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "componentGovernance: the optional section validates and leaves the suite contract unchanged"
# Appends a componentGovernance section to the fixture descriptor.
cg_variant() {
  local out="$1" body="$2"
  { cat "$DESCRIPTOR"; printf 'componentGovernance:\n%s\n' "$body"; } > "$out"
}
cg_variant "$TMP/cg.yaml" '  upstream: https://community.opengroup.org/osdu/platform/system/demo
  image: demo-service
  module: provider/demo-azure
  profiles: [core, azure]
  ignoreDirectories: [demo-acceptance-test/python, testing]'
engine --contract-only --descriptor "$DESCRIPTOR" --report "$TMP/cg-base.json" > /dev/null || die "base descriptor rejected"
engine --contract-only --descriptor "$TMP/cg.yaml" --report "$TMP/cg-ok.json" > /dev/null \
  || die "descriptor with a componentGovernance section rejected"
[ "$(report_field "$TMP/cg-ok.json" "r['contract']")" = "$(report_field "$TMP/cg-base.json" "r['contract']")" ] \
  || die "componentGovernance changed the suite contract"
ok "valid section accepted, contract unchanged"
cg_variant "$TMP/cg-key.yaml" '  upstream: https://community.opengroup.org/osdu/platform/system/demo
  command: rm -rf /'
expect_fail "unknown componentGovernance key" 2 "descriptor.componentGovernance.command" "UNKNOWN_KEY" \
  engine --contract-only --descriptor "$TMP/cg-key.yaml"
cg_variant "$TMP/cg-noup.yaml" '  module: provider/demo-azure'
expect_fail "missing upstream" 2 "descriptor.componentGovernance.upstream is required" "MISSING_KEY" \
  engine --contract-only --descriptor "$TMP/cg-noup.yaml"
cg_variant "$TMP/cg-host.yaml" '  upstream: https://example.com/osdu/platform/system/demo'
expect_fail "upstream outside the OSDU community" 2 "OSDU community project URL" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/cg-host.yaml"
cg_variant "$TMP/cg-git.yaml" '  upstream: https://community.opengroup.org/osdu/platform/system/demo.git'
expect_fail "upstream with .git" 2 "without .git" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/cg-git.yaml"
cg_variant "$TMP/cg-escape.yaml" '  upstream: https://community.opengroup.org/osdu/platform/system/demo
  module: provider/../../etc'
expect_fail "module escaping the repository" 2 "not a repository-relative directory" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/cg-escape.yaml"
cg_variant "$TMP/cg-root.yaml" '  upstream: https://community.opengroup.org/osdu/platform/system/demo
  ignoreDirectories: [./testing]'
expect_fail "ignored directory with a dot segment" 2 "ignoreDirectories[0]" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/cg-root.yaml"
cg_variant "$TMP/cg-module.yaml" '  upstream: https://community.opengroup.org/osdu/platform/system/demo
  module: provider/demo-azure
  ignoreDirectories: [provider]'
expect_fail "ignoring the shipped module" 2 "must not contain the module" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/cg-module.yaml"
cg_variant "$TMP/cg-profiles.yaml" '  upstream: https://community.opengroup.org/osdu/platform/system/demo
  profiles: []'
expect_fail "empty profile list" 2 "at least one profile" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/cg-profiles.yaml"
cg_variant "$TMP/cg-image.yaml" '  upstream: https://community.opengroup.org/osdu/platform/system/demo
  image: Demo/Service'
expect_fail "image name that is not a GHCR package" 2 "lowercase GHCR package name" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/cg-image.yaml"
python3 -c "
import json
cg = json.load(open('$SCHEMA'))['properties']['componentGovernance']
assert cg['required'] == ['upstream'] and cg['additionalProperties'] is False
assert set(cg['properties']) == {'upstream', 'image', 'module', 'profiles', 'ignoreDirectories'}
"
ok "schema publishes the same closed componentGovernance section"

note "halt: templates may reference only non-template, non-secret bindings"
variant "$TMP/bad-tref.yaml" '${DEMO_BASE_URL}search' '${SEARCH_URL}again'
expect_fail "template referencing template" 2 "SEARCH_URL" "TEMPLATE_REF" \
  engine --mode bind --descriptor "$TMP/bad-tref.yaml" --facts "$FACTS" --env-file "$TMP/x.env"
variant "$TMP/bad-sref.yaml" '${DEMO_BASE_URL}search' '${CLIENT_SECRET}leak'
expect_fail "template referencing secret" 2 "CLIENT_SECRET" "TEMPLATE_REF" \
  engine --mode bind --descriptor "$TMP/bad-sref.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: one name cannot live in both bindings and keyVaultBindings"
variant "$TMP/dup.yaml" "SP_PASSWORD: app-sp-password" "VENDOR: app-sp-password"
expect_fail "duplicate env name" 2 "VENDOR" "DESCRIPTOR_INVALID" \
  engine --mode bind --descriptor "$TMP/dup.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "halt: a keyvault binding cannot declare a default"
variant "$TMP/kv-default.yaml" "{ source: keyvault:demo-client-secret }" \
  '{ source: keyvault:demo-client-secret, default: oops }'
expect_fail "keyvault default" 2 "CLIENT_SECRET" "DESCRIPTOR_INVALID" \
  engine --mode bind --descriptor "$TMP/kv-default.yaml" --facts "$FACTS" --env-file "$TMP/x.env"

note "agreement point: caller and facts must agree on gateway and partition"
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$TMP/agree.env" --secrets "$SECRETS" \
  --expect-gateway "https://osdu.spi.example.com" --expect-partition "opendes" \
  --report "$TMP/agree.json" >/dev/null 2>&1 || die "matching expectations must pass"
[ "$(report_field "$TMP/agree.json" "sorted(r['agreement_checked'])")" = "['gateway', 'partition']" ] \
  || die "agreement checks not recorded"
expect_fail "gateway mismatch" 4 "disagree on gateway" "AGREEMENT_MISMATCH" \
  env TESTER_TOKEN=tok-123 python3 "$ENGINE" --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$TMP/x.env" --secrets "$SECRETS" --expect-gateway "https://other.example.com"
expect_fail "partition mismatch" 4 "disagree on partition" "AGREEMENT_MISMATCH" \
  env TESTER_TOKEN=tok-123 python3 "$ENGINE" --mode bind --descriptor "$DESCRIPTOR" --facts "$FACTS" \
  --env-file "$TMP/x.env" --secrets "$SECRETS" --expect-partition "closedes"
ok "trailing-slash-insensitive gateway comparison, typed mismatch"

note "contract-only: reports the contract with no facts, no env file"
engine --contract-only --descriptor "$DESCRIPTOR" --report "$TMP/contract.json" >/dev/null 2>&1 \
  || die "contract-only must succeed on the fixture descriptor"
[ "$(report_field "$TMP/contract.json" "r['contract']['test_dir']")" = "demo-acceptance-test" ] \
  || die "contract-only test_dir wrong"
[ "$(report_field "$TMP/contract.json" "r['mode']")" = "contract-only" ] || die "contract-only mode wrong"
[ "$(report_field "$TMP/contract.json" "sorted(r['key_vault']['secret_names'])")" = "['app-sp-password', 'demo-client-secret']" ] \
  || die "contract-only secret names wrong"
expect_fail "contract-only still halts on a bad descriptor" 2 "bindings.DEMO_TENANT.source 'cosmos'" "UNKNOWN_SOURCE" \
  engine --contract-only --descriptor "$TMP/bad-source.yaml"
RC=0
engine --descriptor "$DESCRIPTOR" >/dev/null 2>&1 || RC=$?
[ "$RC" -ne 0 ] || die "full mode without --mode/--facts/--env-file must be a usage error"
ok "contract-only mode"

note "suites: a descriptor declares named suites of one shape; --suite selects one"
TWO="$TMP/two-suites.yaml"
cat "$DESCRIPTOR" > "$TWO"
cat >> "$TWO" <<'EOF'
  integration:
    type: maven
    path: testing
    mavenArguments: [-pl, demo-test-azure, -am, test]
    bindings:
      DEMO_BASE_URL: { source: gateway, suffix: / }
      TESTER_TOKEN: { source: user }
EOF
engine --contract-only --descriptor "$TWO" --report "$TMP/suite-default.json" >/dev/null 2>&1 \
  || die "two-suite descriptor must validate"
[ "$(report_field "$TMP/suite-default.json" "r['contract']['suite']")" = "acceptance" ] || die "default suite is acceptance"
[ "$(report_field "$TMP/suite-default.json" "r['contract']['suites']")" = "{'acceptance': 'demo-acceptance-test', 'integration': 'testing'}" ] \
  || die "contract must list every suite path"
engine --contract-only --suite integration --descriptor "$TWO" --report "$TMP/suite-int.json" >/dev/null 2>&1 \
  || die "--suite integration must resolve"
[ "$(report_field "$TMP/suite-int.json" "r['contract']['test_dir']")" = "testing" ] || die "selected suite test_dir wrong"
[ "$(report_field "$TMP/suite-int.json" "r['contract']['maven_arguments']")" = "['-pl', 'demo-test-azure', '-am', 'test']" ] \
  || die "selected suite maven arguments wrong"
ENV_INT="$TMP/int.env"
TESTER_TOKEN="tok-int" engine --mode run --suite integration --descriptor "$TWO" --facts "$FACTS" \
  --env-file "$ENV_INT" --report "$TMP/int-run.json" >/dev/null 2>&1 || die "run mode must honor --suite"
[ "$(env_value "$ENV_INT" DEMO_BASE_URL)" = "$(report_field "$FACTS" "r['base_url'].rstrip('/') + '/'")" ] || die "suite binding not resolved"
grep -q "^LEGAL_TAG=" "$ENV_INT" && die "another suite's binding leaked into the env file"
expect_fail "an undeclared suite halts" 2 "declares no suite named 'smoke'" "DESCRIPTOR_INVALID" \
  engine --contract-only --suite smoke --descriptor "$TWO"
sed 's/^  integration:/  Integration:/' "$TWO" > "$TMP/bad-suite-name.yaml"
expect_fail "suite names are lowercase slugs" 2 "suite names are lowercase slugs" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/bad-suite-name.yaml"
ok "named suites"

note "token: the caller's bearer arrives as RESOLVER_TOKEN, never as a default"
variant "$TMP/token.yaml" "TESTER_TOKEN: { source: user }" "TESTER_TOKEN: { source: token }"
ENV_TOK="$TMP/token.env"
RESOLVER_TOKEN="tok-minted" engine --mode run --descriptor "$TMP/token.yaml" --facts "$FACTS" --secrets "$SECRETS" \
  --env-file "$ENV_TOK" --report "$TMP/token.json" >/dev/null 2>&1 || die "token source must resolve from RESOLVER_TOKEN"
[ "$(env_value "$ENV_TOK" TESTER_TOKEN)" = "tok-minted" ] || die "token value wrong"
TESTER_TOKEN="tok-explicit" RESOLVER_TOKEN="tok-minted" engine --mode run --descriptor "$TMP/token.yaml" --facts "$FACTS" --secrets "$SECRETS" \
  --env-file "$ENV_TOK" --report "$TMP/token2.json" >/dev/null 2>&1 || die "explicit env must still win for token"
[ "$(env_value "$ENV_TOK" TESTER_TOKEN)" = "tok-explicit" ] || die "explicit env did not win over RESOLVER_TOKEN"
expect_fail "run refuses without a token" 3 "unresolved required bindings: TESTER_TOKEN" "ENV_NOT_READY" \
  env -u RESOLVER_TOKEN python3 "$ENGINE" --mode run --descriptor "$TMP/token.yaml" --facts "$FACTS" --secrets "$SECRETS" --env-file "$TMP/none.env"
[ "$(report_field "$TMP/fail-report.json" "r['missing'][0]['reason']")" = "source token: set RESOLVER_TOKEN to the caller's bearer (spi token)" ] \
  || die "missing token must say how to supply it"
variant "$TMP/token-default.yaml" "TESTER_TOKEN: { source: user }" 'TESTER_TOKEN: { source: token, default: "x" }'
expect_fail "a token default is a secret in the repository" 2 "default is not valid for source token" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/token-default.yaml"
ok "token source"

note "noAccessToken: the no-access bearer arrives as RESOLVER_NO_ACCESS_TOKEN, never as a default"
variant "$TMP/noaccess.yaml" "TESTER_TOKEN: { source: user }" "NO_ACCESS_TOKEN: { source: noAccessToken }"
ENV_NA="$TMP/noaccess.env"
RESOLVER_NO_ACCESS_TOKEN="tok-none" engine --mode run --descriptor "$TMP/noaccess.yaml" --facts "$FACTS" --secrets "$SECRETS" \
  --env-file "$ENV_NA" --report "$TMP/noaccess.json" >/dev/null 2>&1 || die "noAccessToken must resolve from RESOLVER_NO_ACCESS_TOKEN"
[ "$(env_value "$ENV_NA" NO_ACCESS_TOKEN)" = "tok-none" ] || die "noAccessToken value wrong"
expect_fail "run refuses without the no-access token" 3 "unresolved required bindings: NO_ACCESS_TOKEN" "ENV_NOT_READY" \
  env -u RESOLVER_NO_ACCESS_TOKEN RESOLVER_TOKEN="tok-minted" python3 "$ENGINE" --mode run --descriptor "$TMP/noaccess.yaml" --facts "$FACTS" --secrets "$SECRETS" --env-file "$TMP/none.env"
[ "$(report_field "$TMP/fail-report.json" "r['missing'][0]['reason']")" = "source noAccessToken: set RESOLVER_NO_ACCESS_TOKEN to the no-access identity's bearer (spi token --no-access)" ] \
  || die "missing no-access token must say how to supply it"
expect_fail "run refuses an empty no-access token" 3 "unresolved required bindings: NO_ACCESS_TOKEN" "ENV_NOT_READY" \
  env RESOLVER_NO_ACCESS_TOKEN="" RESOLVER_TOKEN="tok-minted" python3 "$ENGINE" --mode run --descriptor "$TMP/noaccess.yaml" --facts "$FACTS" --secrets "$SECRETS" --env-file "$TMP/none.env"
variant "$TMP/noaccess-default.yaml" "TESTER_TOKEN: { source: user }" 'NO_ACCESS_TOKEN: { source: noAccessToken, default: "x" }'
expect_fail "a no-access token default is a secret in the repository" 2 "default is not valid for source noAccessToken" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/noaccess-default.yaml"
ok "noAccessToken source"

note "memberToken: the member bearer arrives as RESOLVER_MEMBER_TOKEN, never as a default"
variant "$TMP/member.yaml" "TESTER_TOKEN: { source: user }" "MEMBER_TOKEN: { source: memberToken }"
ENV_MB="$TMP/member.env"
RESOLVER_MEMBER_TOKEN="tok-member" engine --mode run --descriptor "$TMP/member.yaml" --facts "$FACTS" --secrets "$SECRETS" \
  --env-file "$ENV_MB" --report "$TMP/member.json" >/dev/null 2>&1 || die "memberToken must resolve from RESOLVER_MEMBER_TOKEN"
[ "$(env_value "$ENV_MB" MEMBER_TOKEN)" = "tok-member" ] || die "memberToken value wrong"
expect_fail "run refuses without the member token" 3 "unresolved required bindings: MEMBER_TOKEN" "ENV_NOT_READY" \
  env -u RESOLVER_MEMBER_TOKEN RESOLVER_TOKEN="tok-minted" python3 "$ENGINE" --mode run --descriptor "$TMP/member.yaml" --facts "$FACTS" --secrets "$SECRETS" --env-file "$TMP/none.env"
[ "$(report_field "$TMP/fail-report.json" "r['missing'][0]['reason']")" = "source memberToken: set RESOLVER_MEMBER_TOKEN to the member identity's bearer (spi token --member)" ] \
  || die "missing member token must say how to supply it"
expect_fail "run refuses an empty member token" 3 "unresolved required bindings: MEMBER_TOKEN" "ENV_NOT_READY" \
  env RESOLVER_MEMBER_TOKEN="" RESOLVER_TOKEN="tok-minted" python3 "$ENGINE" --mode run --descriptor "$TMP/member.yaml" --facts "$FACTS" --secrets "$SECRETS" --env-file "$TMP/none.env"
variant "$TMP/member-default.yaml" "TESTER_TOKEN: { source: user }" 'MEMBER_TOKEN: { source: memberToken, default: "x" }'
expect_fail "a member token default is a secret in the repository" 2 "default is not valid for source memberToken" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/member-default.yaml"
ok "memberToken source"

note "role: a role of the descriptor's own service, its bearer from RESOLVER_ROLE_<ROLE>_TOKEN and its id from test_roles"
variant "$TMP/role.yaml" "TESTER_TOKEN: { source: user }" "ADMIN_TOKEN: { source: role:ADMIN:token }
      ADMIN_ID: { source: role:ADMIN:id }
      MEMBER_TOKEN: { source: memberToken }
      RUN_TOKEN: { source: token }
      RUN_TOKEN_AGAIN: { source: token }"
ENV_RL="$TMP/role.env"
RESOLVER_ROLE_ADMIN_TOKEN="tok-admin" RESOLVER_MEMBER_TOKEN="tok-member" RESOLVER_TOKEN="tok-minted" \
  engine --mode run --descriptor "$TMP/role.yaml" --facts "$FACTS" --secrets "$SECRETS" \
  --env-file "$ENV_RL" --report "$TMP/role.json" >/dev/null 2>&1 || die "role sources must resolve"
[ "$(env_value "$ENV_RL" ADMIN_TOKEN)" = "tok-admin" ] || die "role token value wrong"
[ "$(env_value "$ENV_RL" ADMIN_ID)" = "admin-client-id" ] || die "role id must read test_roles.<service>.<ROLE>.client_id"
[ "$(report_field "$TMP/role.json" "r['contract']['callers']")" = "['memberToken', 'role:ADMIN:token', 'token']" ] \
  || die "contract.callers must list each bound caller once, sorted, without role ids"
[ "$(report_field "$TMP/happy.json" "r['contract']['callers']")" = "[]" ] || die "a descriptor that binds no caller reports none"
expect_fail "run refuses without the role token" 3 "unresolved required bindings: ADMIN_TOKEN" "ENV_NOT_READY" \
  env -u RESOLVER_ROLE_ADMIN_TOKEN RESOLVER_MEMBER_TOKEN="tok-member" RESOLVER_TOKEN="tok-minted" python3 "$ENGINE" --mode run --descriptor "$TMP/role.yaml" --facts "$FACTS" --secrets "$SECRETS" --env-file "$TMP/none.env"
[ "$(report_field "$TMP/fail-report.json" "r['missing'][0]['reason']")" = "source role:ADMIN:token: set RESOLVER_ROLE_ADMIN_TOKEN to the demo ADMIN identity's bearer (spi token --role demo:ADMIN)" ] \
  || die "missing role token must say how to supply it"
expect_fail "run refuses an empty role token" 3 "unresolved required bindings: ADMIN_TOKEN" "ENV_NOT_READY" \
  env RESOLVER_ROLE_ADMIN_TOKEN="" RESOLVER_MEMBER_TOKEN="tok-member" RESOLVER_TOKEN="tok-minted" python3 "$ENGINE" --mode run --descriptor "$TMP/role.yaml" --facts "$FACTS" --secrets "$SECRETS" --env-file "$TMP/none.env"
expect_fail "an older stack publishes no test_roles" 3 "unresolved required bindings: ADMIN_ID" "ENV_NOT_READY" \
  env RESOLVER_ROLE_ADMIN_TOKEN="tok-admin" RESOLVER_MEMBER_TOKEN="tok-member" RESOLVER_TOKEN="tok-minted" python3 "$ENGINE" --mode run --descriptor "$TMP/role.yaml" --facts "$FACTS_TODAY" --secrets "$SECRETS" --env-file "$TMP/none.env"
[ "$(report_field "$TMP/fail-report.json" "r['missing'][0]['reason']")" = "source role:ADMIN:id: the environment publishes no demo ADMIN role identity (test_roles.demo.ADMIN)" ] \
  || die "missing role id must name the stack fact"
variant "$TMP/role-deploy.yaml" "TESTER_TOKEN: { source: user }" "PRIVILEGED_TOKEN: { source: role:PRIVILEGED_USER:token }"
expect_fail "the deploy caller is not a role identity" 3 "unresolved required bindings: PRIVILEGED_TOKEN" "ENV_NOT_READY" \
  env RESOLVER_ROLE_PRIVILEGED_USER_TOKEN="tok-x" python3 "$ENGINE" --mode run --descriptor "$TMP/role-deploy.yaml" --facts "$FACTS" --secrets "$SECRETS" --env-file "$TMP/none.env"
[ "$(report_field "$TMP/fail-report.json" "r['missing'][0]['reason']")" = "source role:PRIVILEGED_USER:token: test_roles.demo.PRIVILEGED_USER is played by the deploy caller, not a role identity; bind source token for the deploy caller" ] \
  || die "a deploy-played role must say to bind token"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['test_roles'] = ['not', 'a', 'mapping']
json.dump(facts, open('$TMP/facts-roles-list.json', 'w'))
"
expect_fail "a malformed test_roles is a facts contract failure" 4 "test_roles" "FACTS_INVALID" \
  env RESOLVER_ROLE_ADMIN_TOKEN="tok-admin" RESOLVER_MEMBER_TOKEN="tok-member" RESOLVER_TOKEN="tok-minted" python3 "$ENGINE" --mode run --descriptor "$TMP/role.yaml" --facts "$TMP/facts-roles-list.json" --secrets "$SECRETS" --env-file "$TMP/none.env"
variant "$TMP/role-default.yaml" "TESTER_TOKEN: { source: user }" 'ADMIN_TOKEN: { source: role:ADMIN:token, default: "x" }'
expect_fail "a role token default is a secret in the repository" 2 "default is not valid for source role:ADMIN:token" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/role-default.yaml"
variant "$TMP/role-id-default.yaml" "TESTER_TOKEN: { source: user }" 'ADMIN_ID: { source: role:ADMIN:id, default: "x" }'
expect_fail "a role id default selects an identity in the repository" 2 "default is not valid for source role:ADMIN:id" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/role-id-default.yaml"
variant "$TMP/role-lower.yaml" "TESTER_TOKEN: { source: user }" "ADMIN_TOKEN: { source: role:admin:token }"
expect_fail "role names are uppercase" 2 "is not in the source vocabulary" "UNKNOWN_SOURCE" \
  engine --contract-only --descriptor "$TMP/role-lower.yaml"
python3 - "$SCHEMA" <<'PY'
import json, re, sys
pattern = re.compile(json.load(open(sys.argv[1]))["$defs"]["binding"]["properties"]["source"]["pattern"])
for good in ("role:ADMIN:token", "role:OWNER_USER:id"):
    assert pattern.search(good), good
for bad in ("role:admin:token", "role:ADMIN", "role:ADMIN:secret", "role:_ADMIN:id"):
    assert not pattern.search(bad), bad
PY
ok "role sources"

note "infra: wrong facts apiVersion is a typed refusal"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['apiVersion'] = 'spi.osdu.dev/v2'
json.dump(facts, open('$TMP/facts-v2.json', 'w'))
"
expect_fail "facts apiVersion" 4 "spi.osdu.dev/v2" "FACTS_API_VERSION" \
  engine --mode bind --descriptor "$DESCRIPTOR" --facts "$TMP/facts-v2.json" --env-file "$TMP/x.env"

note "schema file: published contract parses and pins version 3"
python3 -c "
import json
schema = json.load(open('$SCHEMA'))
assert schema['properties']['schemaVersion']['const'] == 3
assert 'keyvault:' in schema['\$defs']['binding']['properties']['source']['pattern']
"
ok "service-descriptor.schema.json consistent"

note "published descriptor examples validate against the engine"
ROOT="$HERE/../../.."
for doc in "$ROOT/doc/src/architecture/deploy_test.md" \
           "$ROOT/.github/actions/acceptance-resolver/README.md"; do
  python3 - "$doc" "$TMP/doc-example.yaml" <<'PY'
import sys
blocks, buf, fence = [], [], False
for line in open(sys.argv[1]):
    stripped = line.rstrip("\n")
    if stripped.strip() == "```yaml":
        fence, buf = True, []
    elif stripped.strip() == "```" and fence:
        fence = False
        if any(".spi/service.yaml" in b for b in buf):
            blocks.append("\n".join(buf) + "\n")
    elif fence:
        buf.append(stripped)
assert len(blocks) == 1, \
    f"expected exactly one descriptor example in {sys.argv[1]}, found {len(blocks)}"
open(sys.argv[2], "w").write(blocks[0])
PY
  RC=0
  engine --mode bind --descriptor "$TMP/doc-example.yaml" --facts "$FACTS" \
    --env-file "$TMP/doc-example.env" --report "$TMP/doc-example.json" \
    >/dev/null 2>"$TMP/doc-example-err.txt" || RC=$?
  [ "$RC" -eq 0 ] || die "descriptor example in $doc does not validate (exit $RC): $(cat "$TMP/doc-example-err.txt")"
done
ok "published examples are valid schema v3"

note "deploy only: an empty tests map validates with no suite and refuses resolution"
cat > "$TMP/deploy-only.yaml" <<'EOF'
schemaVersion: 3
service:
  name: demo
  archetype: java-maven-azure
tests: {}
EOF
engine --contract-only --descriptor "$TMP/deploy-only.yaml" --report "$TMP/deploy-only.json" > /dev/null \
  || die "deploy-only descriptor rejected"
[ "$(report_field "$TMP/deploy-only.json" "r['contract']['suites']")" = "{}" ] || die "deploy-only contract reports suites"
[ "$(report_field "$TMP/deploy-only.json" "r['service']")" = "demo" ] || die "deploy-only contract lost the service name"
expect_fail "deploy-only run" 2 "deploy only" "DESCRIPTOR_INVALID" \
  engine --mode run --descriptor "$TMP/deploy-only.yaml" --facts "$FACTS" --env-file "$TMP/deploy-only.env"
[ ! -e "$TMP/deploy-only.env" ] || die "deploy-only run wrote an env file"
python3 - "$DESCRIPTOR" "$TMP/no-acceptance.yaml" <<'PY'
import sys
text = open(sys.argv[1]).read()
assert "\n  acceptance:\n" in text
open(sys.argv[2], "w").write(text.replace("\n  acceptance:\n", "\n  integration:\n", 1))
PY
expect_fail "suites without acceptance" 2 "tests.acceptance is required" "MISSING_KEY" \
  engine --contract-only --descriptor "$TMP/no-acceptance.yaml"
python3 -c "
import json
tests = json.load(open('$SCHEMA'))['properties']['tests']
assert 'required' not in tests and {'maxProperties': 0} in tests['anyOf'] and {'required': ['acceptance']} in tests['anyOf']
"
ok "schema allows an empty tests map and otherwise requires acceptance"

note "forwards: the published target reaches the report; run mode refuses an unpublished one"
variant "$TMP/fwd.yaml" "dependencies: [entitlements]" "dependencies: [entitlements]
    forwards: [elasticsearch]"
python3 -c "
import json
facts = json.load(open('$FACTS'))
facts['forwards'] = {'elasticsearch': {'namespace': 'platform', 'pod': 'elasticsearch-es-default-0', 'port': 9200}}
json.dump(facts, open('$TMP/facts-fwd.json', 'w'))
facts['forwards'] = {'elasticsearch': {'namespace': 'platform', 'pod': 'ES 0', 'port': '9200'}}
json.dump(facts, open('$TMP/facts-fwd-bad.json', 'w'))
facts['forwards'] = {'elasticsearch': {'namespace': 'platform', 'pod': 'elasticsearch-es-default-0', 'port': 19200}}
json.dump(facts, open('$TMP/facts-fwd-port.json', 'w'))
facts['forwards'] = {'elasticsearch': {'namespace': 'platform', 'pod': 'elasticsearch.master-0', 'port': 9200}}
json.dump(facts, open('$TMP/facts-fwd-dotted.json', 'w'))
facts['forwards'] = {'elasticsearch': {'namespace': 'plat.form', 'pod': 'elasticsearch-es-default-0', 'port': 9200}}
json.dump(facts, open('$TMP/facts-fwd-dotted-ns.json', 'w'))
"
engine --contract-only --descriptor "$TMP/fwd.yaml" --report "$TMP/fwd-contract.json" > /dev/null \
  || die "forwards descriptor rejected"
[ "$(report_field "$TMP/fwd-contract.json" "r['contract']['forwards']")" = "['elasticsearch']" ] \
  || die "contract report lost forwards"
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$TMP/fwd.yaml" --facts "$TMP/facts-fwd.json" \
  --env-file "$TMP/fwd.env" --secrets "$SECRETS" --report "$TMP/fwd.json" >/dev/null 2>&1 \
  || die "run with a published forward failed"
[ "$(report_field "$TMP/fwd.json" "r['forwards']")" = "[{'name': 'elasticsearch', 'namespace': 'platform', 'pod': 'elasticsearch-es-default-0', 'port': 9200}]" ] \
  || die "published forward target not reported"
ok "published forward target reported"
expect_fail "unpublished forward in run mode" 3 "no forward target for: elasticsearch" "ENV_NOT_READY" \
  env TESTER_TOKEN=tok-123 python3 "$ENGINE" --mode run --descriptor "$TMP/fwd.yaml" --facts "$FACTS" \
  --env-file "$TMP/fwd-miss.env" --secrets "$SECRETS"
[ ! -e "$TMP/fwd-miss.env" ] || die "unpublished forward left an env file"
TESTER_TOKEN="tok-123" engine --mode bind --descriptor "$TMP/fwd.yaml" --facts "$FACTS" \
  --env-file "$TMP/fwd-bind.env" --secrets "$SECRETS" --report "$TMP/fwd-bind.json" >/dev/null 2>&1 \
  || die "bind must warn, not fail, on an unpublished forward"
[ "$(report_field "$TMP/fwd-bind.json" "r['forwards']")" = "[]" ] || die "bind reported an unpublished target"
ok "bind mode warns on an unpublished forward"
expect_fail "malformed forward target" 4 "facts.forwards.elasticsearch" "FACTS_MALFORMED" \
  env TESTER_TOKEN=tok-123 python3 "$ENGINE" --mode run --descriptor "$TMP/fwd.yaml" --facts "$TMP/facts-fwd-bad.json" \
  --env-file "$TMP/fwd-bad.env" --secrets "$SECRETS"
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$TMP/fwd.yaml" --facts "$TMP/facts-fwd-dotted.json" \
  --env-file "$TMP/fwd-dotted.env" --secrets "$SECRETS" --report "$TMP/fwd-dotted.json" >/dev/null 2>&1 \
  || die "a dotted pod name is a valid DNS subdomain"
ok "pod names follow the DNS-subdomain rule"
expect_fail "dotted namespace" 4 "facts.forwards.elasticsearch" "FACTS_MALFORMED" \
  env TESTER_TOKEN=tok-123 python3 "$ENGINE" --mode run --descriptor "$TMP/fwd.yaml" --facts "$TMP/facts-fwd-dotted-ns.json" \
  --env-file "$TMP/fwd-dotted-ns.env" --secrets "$SECRETS"
variant "$TMP/fwd-unknown.yaml" "dependencies: [entitlements]" "dependencies: [entitlements]
    forwards: [postgresql]"
expect_fail "unknown forward target" 2 "'postgresql' is not a forward target" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/fwd-unknown.yaml"
variant "$TMP/fwd-dup.yaml" "dependencies: [entitlements]" "dependencies: [entitlements]
    forwards: [elasticsearch, elasticsearch]"
expect_fail "duplicate forward target" 2 "lists a target twice" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/fwd-dup.yaml"
note "forward bindings: host and port come from the published target, the host from the caller"
variant "$TMP/fwd-bind.yaml" "dependencies: [entitlements]" "dependencies: [entitlements]
    forwards: [elasticsearch]"
python3 - "$TMP/fwd-bind.yaml" <<'PY'
import sys
path = sys.argv[1]
text = open(path).read()
old = "      CLIENT_SECRET: { source: keyvault:demo-client-secret }\n"
assert text.count(old) == 1
open(path, "w").write(text.replace(old, old
    + "      ELASTIC_HOST: { source: forward:elasticsearch:host }\n"
    + "      ELASTIC_PORT: { source: forward:elasticsearch:port }\n"
    + "      ELASTIC_URL: { source: template, value: \"https://${ELASTIC_HOST}:${ELASTIC_PORT}\" }\n"))
PY
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$TMP/fwd-bind.yaml" --facts "$TMP/facts-fwd-port.json" \
  --env-file "$TMP/fwd-local.env" --secrets "$SECRETS" >/dev/null 2>&1 \
  || die "run with forward bindings failed"
[ "$(env_value "$TMP/fwd-local.env" ELASTIC_HOST)" = "localhost" ] || die "forward host did not default to localhost"
[ "$(env_value "$TMP/fwd-local.env" ELASTIC_PORT)" = "19200" ] || die "forward port is not the published port"
[ "$(env_value "$TMP/fwd-local.env" ELASTIC_URL)" = "https://localhost:19200" ] || die "template lost the forward bindings"
ok "forward bindings default to localhost and the published port"
TESTER_TOKEN="tok-123" engine --mode run --descriptor "$TMP/fwd-bind.yaml" --facts "$TMP/facts-fwd-port.json" \
  --env-file "$TMP/fwd-alias.env" --secrets "$SECRETS" --forward-host host.containers.internal >/dev/null 2>&1 \
  || die "run with --forward-host failed"
[ "$(env_value "$TMP/fwd-alias.env" ELASTIC_HOST)" = "host.containers.internal" ] || die "--forward-host ignored"
[ "$(env_value "$TMP/fwd-alias.env" ELASTIC_PORT)" = "19200" ] || die "--forward-host changed the port"
ok "--forward-host names the host"
ELASTIC_HOST=127.0.0.1 TESTER_TOKEN="tok-123" engine --mode run --descriptor "$TMP/fwd-bind.yaml" \
  --facts "$TMP/facts-fwd-port.json" --env-file "$TMP/fwd-env.env" --secrets "$SECRETS" >/dev/null 2>&1 \
  || die "run with an explicit forward host failed"
[ "$(env_value "$TMP/fwd-env.env" ELASTIC_HOST)" = "127.0.0.1" ] || die "explicit environment lost to a forward binding"
ok "explicit environment wins over a forward binding"
expect_fail "unpublished forward behind bindings" 3 "no forward target for: elasticsearch" "ENV_NOT_READY" \
  env TESTER_TOKEN=tok-123 python3 "$ENGINE" --mode run --descriptor "$TMP/fwd-bind.yaml" --facts "$FACTS" \
  --env-file "$TMP/fwd-bind-miss.env" --secrets "$SECRETS"
rc=0
engine --contract-only --descriptor "$TMP/fwd-bind.yaml" --forward-host 'host;id' >/dev/null 2>"$TMP/stderr.txt" || rc=$?
[ "$rc" -eq 2 ] && grep -qF -- "--forward-host must be a hostname" "$TMP/stderr.txt" \
  || die "unsafe --forward-host accepted"
ok "unsafe --forward-host refused"
variant "$TMP/fwd-undeclared.yaml" "{ source: keyvault:demo-client-secret }" \
  "{ source: keyvault:demo-client-secret }
      ELASTIC_HOST: { source: forward:elasticsearch:host }"
expect_fail "forward binding without forwards" 2 "binds forward 'elasticsearch'" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/fwd-undeclared.yaml"
DESCRIPTOR="$TMP/fwd-bind.yaml" variant "$TMP/fwd-default.yaml" "      ELASTIC_PORT: { source: forward:elasticsearch:port }" \
  "      ELASTIC_PORT: { source: forward:elasticsearch:port, default: \"9200\" }"
expect_fail "forward binding with a default" 2 "default is not valid for source forward:elasticsearch:port" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/fwd-default.yaml"
DESCRIPTOR="$TMP/fwd-bind.yaml" variant "$TMP/fwd-qualifier.yaml" "forward:elasticsearch:port }" "forward:elasticsearch:url }"
expect_fail "unknown forward qualifier" 2 "'forward:elasticsearch:url' is not in the source vocabulary" "UNKNOWN_SOURCE" \
  engine --contract-only --descriptor "$TMP/fwd-qualifier.yaml"
python3 - "$SCHEMA" <<'PY'
import json, re, sys
pattern = re.compile(json.load(open(sys.argv[1]))["$defs"]["binding"]["properties"]["source"]["pattern"])
for good in ("forward:elasticsearch:host", "forward:elasticsearch:port"):
    assert pattern.search(good), good
for bad in ("forward:elasticsearch", "forward:elasticsearch:url", "forward::host"):
    assert not pattern.search(bad), bad
PY
ok "schema admits forward host and port sources only"
python3 - "$SCHEMA" "$ENGINE" <<'PY'
import importlib.util, json, sys
schema = json.load(open(sys.argv[1]))
spec = importlib.util.spec_from_file_location("resolve", sys.argv[2])
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
enum = schema["$defs"]["suite"]["properties"]["forwards"]["items"]["enum"]
assert sorted(enum) == sorted(engine.FORWARD_NAMES), (enum, engine.FORWARD_NAMES)
PY
ok "schema and engine agree on forward targets"

note "pytest: a suite type with its own argv and requirements"
PYT="$TMP/pytest.yaml"
cat > "$PYT" <<'EOF'
schemaVersion: 3
service: { name: unit, archetype: java-maven-azure }
tests:
  acceptance:
    type: pytest
    path: unit-acceptance-test
    requirements: [requirements.txt, v3/requirements.txt]
    pytestArguments: [test_unit_service_v3.py]
    bindings:
      VIRTUAL_SERVICE_HOST_NAME: { source: gatewayHost }
      BASE_URL: { source: static, value: /api/unit }
      MY_TENANT: { source: partition }
      PRIVILEGED_USER_TOKEN: { source: token }
EOF
engine --contract-only --descriptor "$PYT" --report "$TMP/pyt.json" >/dev/null 2>&1 || die "pytest descriptor must validate"
[ "$(report_field "$TMP/pyt.json" "r['contract']['test_type']")" = "pytest" ] || die "pytest test_type wrong"
[ "$(report_field "$TMP/pyt.json" "r['contract']['arguments']")" = "['test_unit_service_v3.py']" ] || die "pytest arguments wrong"
[ "$(report_field "$TMP/pyt.json" "r['contract']['maven_arguments']")" = "[]" ] || die "a pytest suite must carry no Maven arguments"
[ "$(report_field "$TMP/pyt.json" "r['contract']['suite_specs']['acceptance'] == dict(path='unit-acceptance-test', type='pytest', requirements=['requirements.txt', 'v3/requirements.txt'])")" = "True" ] \
  || die "suite_specs must carry type and requirements"
ok "pytest contract"
DESCRIPTOR="$PYT" variant "$TMP/pyt-default.yaml" "    requirements: [requirements.txt, v3/requirements.txt]
    pytestArguments: [test_unit_service_v3.py]
" ""
engine --contract-only --descriptor "$TMP/pyt-default.yaml" --report "$TMP/pyt-default.json" >/dev/null 2>&1 \
  || die "pytest defaults must validate"
[ "$(report_field "$TMP/pyt-default.json" "r['contract']['arguments']")" = "[]" ] || die "pytest arguments default to none"
[ "$(report_field "$TMP/pyt-default.json" "r['contract']['requirements']")" = "['requirements.txt']" ] || die "requirements default wrong"
[ "$(report_field "$TMP/contract.json" "r['contract']['arguments']")" = "$(report_field "$TMP/contract.json" "r['contract']['maven_arguments']")" ] \
  || die "a Maven suite's arguments must equal its maven_arguments"
ok "pytest defaults and Maven compatibility"
DESCRIPTOR="$PYT" variant "$TMP/pyt-maven-key.yaml" "pytestArguments:" "mavenArguments:"
expect_fail "mavenArguments on a pytest suite" 2 "mavenArguments is only valid for type maven" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/pyt-maven-key.yaml"
variant "$TMP/maven-pytest-key.yaml" "    path: demo-acceptance-test" "    path: demo-acceptance-test
    requirements: [requirements.txt]"
expect_fail "requirements on a Maven suite" 2 "requirements is only valid for type pytest" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/maven-pytest-key.yaml"
DESCRIPTOR="$PYT" variant "$TMP/pyt-escape.yaml" "v3/requirements.txt]" "../requirements.txt]"
expect_fail "requirements outside the suite" 2 "requirements[1] must be a path inside the suite" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/pyt-escape.yaml"
DESCRIPTOR="$PYT" variant "$TMP/pyt-fwd.yaml" "    pytestArguments:" "    forwards: [elasticsearch]
    pytestArguments:"
expect_fail "forwards on a pytest suite" 2 "forwards is only valid for type maven" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/pyt-fwd.yaml"
DESCRIPTOR="$PYT" variant "$TMP/pyt-fwd-empty.yaml" "    pytestArguments:" "    forwards: []
    pytestArguments:"
expect_fail "empty forwards on a pytest suite" 2 "forwards is only valid for type maven" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/pyt-fwd-empty.yaml"
cat "$PYT" > "$TMP/pyt-shared.yaml"
cat >> "$TMP/pyt-shared.yaml" <<'EOF'
  integration:
    type: maven
    path: unit-acceptance-test
EOF
expect_fail "a shared path with two types" 2 "shares path 'unit-acceptance-test' with tests.acceptance" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/pyt-shared.yaml"
DESCRIPTOR="$PYT" variant "$TMP/pyt-type.yaml" "type: pytest" "type: npm"
expect_fail "unknown suite type" 2 "type must be one of: maven, pytest" "DESCRIPTOR_INVALID" \
  engine --contract-only --descriptor "$TMP/pyt-type.yaml"

note "gatewayHost: the gateway's host without scheme or path"
RESOLVER_TOKEN="tok-123" engine --mode run --descriptor "$PYT" --facts "$FACTS" --env-file "$TMP/pyt.env" \
  >/dev/null 2>&1 || die "pytest run mode failed"
[ "$(env_value "$TMP/pyt.env" VIRTUAL_SERVICE_HOST_NAME)" = "$(report_field "$FACTS" "__import__('urllib.parse').parse.urlsplit(r['base_url']).netloc")" ] \
  || die "gatewayHost must be the host of base_url"
grep -q "^VIRTUAL_SERVICE_HOST_NAME=.*://" "$TMP/pyt.env" && die "gatewayHost must carry no scheme"
python3 - "$FACTS" "$TMP" <<'PY'
import json, sys
facts = json.load(open(sys.argv[1]))
for name, url in (("port", "https://h.example:8443/api/"), ("schemeless", "h.example/api"),
                  ("malformed", "https://[broken/")):
    facts["base_url"] = url
    json.dump(facts, open(f"{sys.argv[2]}/facts-gw-{name}.json", "w"))
PY
RESOLVER_TOKEN="tok-123" engine --mode run --descriptor "$PYT" --facts "$TMP/facts-gw-port.json" --env-file "$TMP/pyt-port.env" \
  >/dev/null 2>&1 || die "pytest run mode with a port failed"
[ "$(env_value "$TMP/pyt-port.env" VIRTUAL_SERVICE_HOST_NAME)" = "h.example:8443" ] || die "gatewayHost must keep the port and drop the path"
RESOLVER_TOKEN="tok-123" expect_fail "gatewayHost on a schemeless base_url" 4 "has no host" "FACTS_INVALID" \
  engine --mode run --descriptor "$PYT" --facts "$TMP/facts-gw-schemeless.json" --env-file "$TMP/x.env"
RESOLVER_TOKEN="tok-123" expect_fail "gatewayHost on a malformed base_url" 4 "has no host" "FACTS_INVALID" \
  engine --mode run --descriptor "$PYT" --facts "$TMP/facts-gw-malformed.json" --env-file "$TMP/x.env"
python3 - "$SCHEMA" <<'PY'
import json, re, sys
schema = json.load(open(sys.argv[1]))
assert re.search(schema["$defs"]["binding"]["properties"]["source"]["pattern"], "gatewayHost")
assert schema["$defs"]["suite"]["properties"]["type"]["enum"] == ["maven", "pytest"]
PY
ok "gatewayHost resolves and the schema agrees"

printf '\nAll acceptance resolver harness checks passed.\n'
