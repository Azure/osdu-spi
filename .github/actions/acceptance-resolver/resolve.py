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

"""Acceptance resolver engine.

Joins the fork-owned service descriptor (.spi/service.yaml, schema v3) with
the stack's facts envelope (spi info --json, apiVersion spi.osdu.dev/v1) and
caller-supplied Key Vault secret values into the environment map an acceptance
suite runs with.

Contract: README.md beside this file. Standard library only. Never calls
Azure or the cluster: facts and secret values arrive as files.
Deterministic: sorted output, no timestamps.

Exit codes:
  0  resolved (bind mode may carry warnings)
  2  descriptor contract violation -- the engine refuses to guess
  3  environment not ready (run mode: a required answer is missing)
  4  infra error (facts contract, agreement mismatch, unsafe value)
"""

import argparse
import errno
import json
import os
import re
import sys
import urllib.parse

ENGINE_VERSION = "1.6.0"
REPORT_SCHEMA = 1

FACTS_API_VERSION = "spi.osdu.dev/v1"

ENV_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,127}$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
GROUP_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@-]{0,254}$")
SECRET_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,126}$")
SUFFIX_RE = re.compile(r"^[A-Za-z0-9._~:/@+-]{1,200}$")
ARG_RE = re.compile(r"^[^\s\x00-\x1f\x7f]{1,240}$")
PATH_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,119}$")
TEMPLATE_REF_RE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]{0,127})\}")
KEYVAULT_SOURCE_RE = re.compile(r"^keyvault:([A-Za-z0-9][A-Za-z0-9-]{0,126})$")
FORWARD_SOURCE_RE = re.compile(r"^forward:([a-z][a-z0-9-]{0,62}):(host|port)$")
ROLE_SOURCE_RE = re.compile(r"^role:([A-Z][A-Z0-9_]{0,62}):(token|id)$")
HOSTNAME_RE = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$")
# The lane's host network sees a forward on localhost; a VM-backed engine passes its host alias.
DEFAULT_FORWARD_HOST = "localhost"

FACT_SOURCES = ("gateway", "gatewayHost", "partition", "openid", "tenant", "legalTag", "domain")
SUITE_TYPES = ("maven", "pytest")
# Each suite type reads its own argv key; the other type's keys are a contract error.
TYPE_KEYS = {
    "maven": ("mavenArguments",),
    "pytest": ("pytestArguments", "requirements"),
}
# Keys a type may not carry at all, even empty.
TYPE_FORBIDDEN = {
    "maven": (),
    "pytest": ("forwards",),
}
DEFAULT_ARGUMENTS = {"maven": ["verify"], "pytest": []}
SUITE_NAME_RE = re.compile(r"^[a-z][a-z0-9-]{0,31}$")
# In-cluster services a suite may reach through a caller-opened port-forward;
# the stack publishes each target under `forwards` and grants exactly those.
FORWARD_NAMES = ("elasticsearch",)
K8S_NAME_RE = re.compile(r"^[a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?$")
# Pod names are DNS subdomains: dot-separated labels, at most 253 characters.
K8S_SUBDOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)[a-z0-9]([-a-z0-9]*[a-z0-9])?(\.[a-z0-9]([-a-z0-9]*[a-z0-9])?)*$")
# componentGovernance (ADR-047): the OSDU community project the fork is built from,
# and repository-relative directories with no "." or ".." segment.
UPSTREAM_URL_RE = re.compile(r"^https://community\.opengroup\.org/osdu(/[A-Za-z0-9_-][A-Za-z0-9._-]*)+$")
MAVEN_PROFILE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
# A GHCR package name, as Validation's image_name (the fork's SERVICE_NAME variable).
IMAGE_NAME_RE = re.compile(r"^[a-z0-9]([a-z0-9._-]{0,98}[a-z0-9])?$")
MAX_IGNORE_DIRECTORIES = 32
VALUE_SOURCES = ("static", "template")
CALLER_SOURCES = ("user", "token", "memberToken", "noAccessToken")
SOURCE_VOCABULARY = FACT_SOURCES + VALUE_SOURCES + CALLER_SOURCES + (
    "keyvault:<name>", "forward:<target>:host", "forward:<target>:port",
    "role:<ROLE>:token", "role:<ROLE>:id")
# The bearers the caller minted for this run; the inputs the resolver takes from
# its own reserved prefix rather than from a binding name.
TOKEN_ENV = "RESOLVER_TOKEN"
MEMBER_TOKEN_ENV = "RESOLVER_MEMBER_TOKEN"
NO_ACCESS_TOKEN_ENV = "RESOLVER_NO_ACCESS_TOKEN"
ROLE_TOKEN_ENV = "RESOLVER_ROLE_{}_TOKEN"
TOKEN_SOURCES = {
    "token": (TOKEN_ENV, "the caller's bearer (spi token)"),
    "memberToken": (MEMBER_TOKEN_ENV, "the member identity's bearer (spi token --member)"),
    "noAccessToken": (NO_ACCESS_TOKEN_ENV, "the no-access identity's bearer (spi token --no-access)"),
}

# `partition` and `legalTag` read the primary entry of the partitions list
# (legal tags are partition-scoped). openid is the issuer URL the stack
# publishes, never derived from tenant_id here. domain is the entitlements
# domain the stack publishes as entitlements_domain. A fact the stack does not
# publish yet resolves as env-not-ready.
FACT_PATHS = {
    "gateway": ("base_url",),
    "gatewayHost": ("base_url",),
    "openid": ("azure", "openid_issuer"),
    "tenant": ("azure", "tenant_id"),
    "domain": ("entitlements_domain",),
}
PARTITION_FACT_KEYS = {"partition": "name", "legalTag": "legal_tag"}
VAULT_NAME_PATH = ("azure", "keyvault")

RESERVED_ENV_NAMES = frozenset({
    "AZURE_CLIENT_ID",
    "AZURE_FEDERATED_TOKEN_FILE",
    "AZURE_SUBSCRIPTION_ID",
    "AZURE_TENANT_ID",
    "BASH_ENV",
    # Ambient on every runner: a binding with one of these names would read
    # the runner's own value as an explicit override, never its source.
    "CI",
    "ENV",
    "HOME",
    "HOSTNAME",
    "JAVA_TOOL_OPTIONS",
    "LANG",
    "LC_ALL",
    "LD_LIBRARY_PATH",
    "LD_PRELOAD",
    "LOGNAME",
    "MAVEN_OPTS",
    "OLDPWD",
    "PATH",
    "PWD",
    "PYTHONPATH",
    "SHELL",
    "SHLVL",
    "TERM",
    "TMPDIR",
    "TZ",
    "USER",
})
RESERVED_ENV_PREFIXES = ("ACTIONS_", "GITHUB_", "RESOLVER_", "RUNNER_", "SPI_STACK_")


class Halt(Exception):
    """Exit 2: the descriptor violates the contract; the engine refuses to guess."""

    def __init__(self, code, detail):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


class EnvNotReady(Exception):
    """Exit 3: a required answer is missing from the environment."""

    def __init__(self, detail):
        super().__init__(f"ENV_NOT_READY: {detail}")
        self.code = "ENV_NOT_READY"
        self.detail = detail


class Infra(Exception):
    """Exit 4: the environment gave a broken or contradictory answer."""

    def __init__(self, code, detail):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


# ---------------------------------------------------------------------------
# Descriptor YAML subset
#
# Same posture as the upstream filter's config reader: a fixed-schema dialect,
# parsed by hand so the engine stays standard-library only. Block mappings,
# block lists of scalars, one level of flow mapping/list, quoted or plain
# scalars, comments. No anchors, no multi-line scalars, no escapes inside
# quoted scalars, no tabs.

def _strip_inline_comment(value):
    # YAML rules: an inline comment's '#' must be preceded by whitespace (or
    # start the value) and must sit outside any quoted scalar.
    quote = ""
    for i, ch in enumerate(value):
        if quote:
            if ch == quote:
                quote = ""
        elif ch in "'\"":
            quote = ch
        elif ch == "#" and (i == 0 or value[i - 1] in " \t"):
            return value[:i]
    return value


def _scalar(text, line_no):
    text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"":
        inner = text[1:-1]
        # The dialect has no escape syntax: a same-kind quote inside (or a
        # backslash, when double-quoted) would be silently misread; refuse it.
        if text[0] in inner or (text[0] == '"' and "\\" in inner):
            raise Halt("DESCRIPTOR_INVALID",
                       f"line {line_no}: unsupported escape inside a quoted scalar")
        return inner
    if text and (text[0] in "'\"" or text[-1] in "'\""):
        raise Halt("DESCRIPTOR_INVALID",
                   f"line {line_no}: unterminated or mismatched quote")
    if text in ("true", "false"):
        return text == "true"
    if re.fullmatch(r"-?[0-9]+", text):
        return int(text)
    for forbidden in ("{", "}", "[", "]", "&", "*", "#"):
        if forbidden in text:
            raise Halt("DESCRIPTOR_INVALID",
                       f"line {line_no}: unquoted scalar contains '{forbidden}'")
    return text


def _split_flow_items(body, line_no):
    items, depth, quote, start = [], 0, "", 0
    for i, ch in enumerate(body):
        if quote:
            if ch == quote:
                quote = ""
        elif ch in "'\"":
            quote = ch
        elif ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
        elif ch == "," and depth == 0:
            items.append(body[start:i])
            start = i + 1
    if quote or depth:
        raise Halt("DESCRIPTOR_INVALID", f"line {line_no}: unterminated flow value")
    items.append(body[start:])
    return [item for item in (piece.strip() for piece in items) if item]


def _flow_value(text, line_no):
    text = text.strip()
    if text.startswith("{"):
        if not text.endswith("}"):
            raise Halt("DESCRIPTOR_INVALID", f"line {line_no}: unterminated flow mapping")
        result = {}
        for item in _split_flow_items(text[1:-1], line_no):
            m = re.match(r"^([A-Za-z0-9_.-]+):\s*(.*)$", item)
            if not m:
                raise Halt("DESCRIPTOR_INVALID",
                           f"line {line_no}: expected 'key: value' inside flow mapping")
            key = m.group(1)
            if key in result:
                raise Halt("DESCRIPTOR_INVALID", f"line {line_no}: duplicate key '{key}'")
            result[key] = _flow_value(m.group(2), line_no)
        return result
    if text.startswith("["):
        if not text.endswith("]"):
            raise Halt("DESCRIPTOR_INVALID", f"line {line_no}: unterminated flow list")
        return [_flow_value(item, line_no) for item in _split_flow_items(text[1:-1], line_no)]
    return _scalar(text, line_no)


def parse_descriptor_yaml(text):
    lines = []
    for idx, raw in enumerate(text.split("\n"), start=1):
        if "\t" in raw:
            raise Halt("DESCRIPTOR_INVALID", f"line {idx}: tabs are not part of the dialect")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        lines.append((idx, indent, raw.strip()))

    def parse_block(pos, indent):
        entries, kind = {}, None
        items = []
        while pos < len(lines):
            line_no, line_indent, body = lines[pos]
            if line_indent < indent:
                break
            if line_indent > indent:
                raise Halt("DESCRIPTOR_INVALID", f"line {line_no}: unexpected indentation")
            if body.startswith("- "):
                if kind == "map":
                    raise Halt("DESCRIPTOR_INVALID",
                               f"line {line_no}: list entry inside a mapping block")
                kind = "list"
                items.append(_flow_value(_strip_inline_comment(body[2:]), line_no))
                pos += 1
                continue
            m = re.match(r"^([A-Za-z0-9_.-]+):(.*)$", body)
            if not m:
                raise Halt("DESCRIPTOR_INVALID", f"line {line_no}: expected 'key:' form")
            if kind == "list":
                raise Halt("DESCRIPTOR_INVALID",
                           f"line {line_no}: mapping entry inside a list block")
            kind = "map"
            key = m.group(1)
            if key in entries:
                raise Halt("DESCRIPTOR_INVALID", f"line {line_no}: duplicate key '{key}'")
            rest = _strip_inline_comment(m.group(2)).strip()
            pos += 1
            if rest:
                entries[key] = _flow_value(rest, line_no)
            else:
                if pos < len(lines) and lines[pos][1] > indent:
                    entries[key], pos = parse_block(pos, lines[pos][1])
                else:
                    entries[key] = {}
        return (items if kind == "list" else entries), pos

    if not lines:
        raise Halt("DESCRIPTOR_INVALID", "descriptor is empty")
    if lines[0][1] != 0:
        raise Halt("DESCRIPTOR_INVALID", f"line {lines[0][0]}: top level must not be indented")
    value, pos = parse_block(0, 0)
    if pos != len(lines):
        raise Halt("DESCRIPTOR_INVALID", f"line {lines[pos][0]}: unexpected indentation")
    if not isinstance(value, dict):
        raise Halt("DESCRIPTOR_INVALID", "descriptor top level must be a mapping")
    return value


# ---------------------------------------------------------------------------
# Descriptor validation (schema v3)

def _require_keys(mapping, allowed, required, where):
    unknown = sorted(set(mapping) - set(allowed))
    if unknown:
        raise Halt("UNKNOWN_KEY", f"{where}.{unknown[0]} is not part of schema v3")
    for key in required:
        if key not in mapping:
            raise Halt("MISSING_KEY", f"{where}.{key} is required")


def _string_field(mapping, key, where, pattern=None):
    value = mapping.get(key)
    if not isinstance(value, str) or not value:
        raise Halt("DESCRIPTOR_INVALID", f"{where}.{key} must be a non-empty string")
    if pattern and not pattern.fullmatch(value):
        raise Halt("DESCRIPTOR_INVALID", f"{where}.{key} is not valid: {value}")
    return value


def _env_name(name, where):
    if not isinstance(name, str) or not ENV_NAME_RE.fullmatch(name):
        raise Halt("DESCRIPTOR_INVALID", f"{where}: '{name}' is not an environment variable name")
    if name in RESERVED_ENV_NAMES or name.startswith(RESERVED_ENV_PREFIXES):
        raise Halt("RESERVED_ENV_NAME", f"{where}: '{name}' is a reserved environment variable name")
    return name


def _slug_list(value, where, pattern, label):
    if value == {}:
        value = []
    if not isinstance(value, list):
        raise Halt("DESCRIPTOR_INVALID", f"{where} must be a list")
    for item in value:
        if not isinstance(item, str) or not pattern.fullmatch(item):
            raise Halt("DESCRIPTOR_INVALID", f"{where}: '{item}' is not a {label}")
    return value


def _repo_dir(value, where):
    if (not isinstance(value, str) or not PATH_RE.fullmatch(value) or value.endswith("/")
            or any(part in ("", ".", "..") for part in value.split("/"))):
        raise Halt("DESCRIPTOR_INVALID", f"{where}: '{value}' is not a repository-relative directory")
    return value


def validate_component_governance(cg):
    """The optional componentGovernance section (ADR-047). The resolver only validates it;
    the component governance pipeline reads it."""
    where = "descriptor.componentGovernance"
    if not isinstance(cg, dict):
        raise Halt("DESCRIPTOR_INVALID", f"{where} must be a mapping")
    _require_keys(cg, ("upstream", "image", "module", "profiles", "ignoreDirectories"), ("upstream",), where)
    upstream = _string_field(cg, "upstream", where)
    if not UPSTREAM_URL_RE.fullmatch(upstream) or upstream.endswith(".git"):
        raise Halt("DESCRIPTOR_INVALID",
                   f"{where}.upstream must be an OSDU community project URL without .git, "
                   f"https://community.opengroup.org/osdu/...: {upstream}")
    if "image" in cg and not IMAGE_NAME_RE.fullmatch(_string_field(cg, "image", where)):
        raise Halt("DESCRIPTOR_INVALID",
                   f"{where}.image must be a lowercase GHCR package name: {cg['image']}")
    if "module" in cg:
        _repo_dir(cg["module"], f"{where}.module")
    if "profiles" in cg:
        profiles = _slug_list(cg["profiles"], f"{where}.profiles", MAVEN_PROFILE_RE, "Maven profile id")
        if not profiles:
            raise Halt("DESCRIPTOR_INVALID", f"{where}.profiles must name at least one profile")
    if "ignoreDirectories" in cg:
        dirs = cg["ignoreDirectories"]
        if dirs == {}:
            dirs = []
        if not isinstance(dirs, list):
            raise Halt("DESCRIPTOR_INVALID", f"{where}.ignoreDirectories must be a list")
        if len(dirs) > MAX_IGNORE_DIRECTORIES:
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.ignoreDirectories names more than {MAX_IGNORE_DIRECTORIES} directories")
        for index, item in enumerate(dirs):
            _repo_dir(item, f"{where}.ignoreDirectories[{index}]")
        if len(set(dirs)) != len(dirs):
            raise Halt("DESCRIPTOR_INVALID", f"{where}.ignoreDirectories lists a directory twice")
        module = cg.get("module")
        if module and any(module == d or module.startswith(d + "/") for d in dirs):
            raise Halt("DESCRIPTOR_INVALID", f"{where}.ignoreDirectories must not contain the module {module}")
    return cg


def _validate_binding(name, binding, where):
    if not isinstance(binding, dict):
        raise Halt("DESCRIPTOR_INVALID", f"{where} must be a mapping")
    _require_keys(binding, ("source", "suffix", "value", "default"), ("source",), where)
    source = binding["source"]
    if not isinstance(source, str):
        raise Halt("DESCRIPTOR_INVALID", f"{where}.source must be a string")

    keyvault = KEYVAULT_SOURCE_RE.fullmatch(source)
    forward = FORWARD_SOURCE_RE.fullmatch(source)
    role = ROLE_SOURCE_RE.fullmatch(source)
    if source not in FACT_SOURCES + VALUE_SOURCES + CALLER_SOURCES and not keyvault \
            and not forward and not role:
        raise Halt(
            "UNKNOWN_SOURCE",
            f"{where}.source '{source}' is not in the source vocabulary: "
            + " | ".join(SOURCE_VOCABULARY),
        )

    if "suffix" in binding:
        if source not in FACT_SOURCES:
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.suffix is only valid for fact sources")
        if not isinstance(binding["suffix"], str) or not SUFFIX_RE.fullmatch(binding["suffix"]):
            raise Halt("DESCRIPTOR_INVALID", f"{where}.suffix is not valid")

    if source in VALUE_SOURCES:
        if "value" not in binding:
            raise Halt("MISSING_KEY", f"{where}.value is required for source {source}")
        if not isinstance(binding["value"], str) or binding["value"] == "":
            raise Halt("DESCRIPTOR_INVALID", f"{where}.value must be a non-empty string")
        if len(binding["value"]) > 240:
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.value exceeds 240 characters, the published "
                       "schema maximum")
    elif "value" in binding:
        raise Halt("DESCRIPTOR_INVALID",
                   f"{where}.value is only valid for sources static and template")

    if "default" in binding:
        if forward:
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.default is not valid for source {source}")
        if keyvault or role or source in TOKEN_SOURCES:
            # A default for a secret would put a secret value in the repository.
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.default is not valid for source {source}")
        if source in VALUE_SOURCES:
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.default is not valid for source {source}")
        if not isinstance(binding["default"], str):
            raise Halt("DESCRIPTOR_INVALID", f"{where}.default must be a string")

    if source == "template":
        refs = TEMPLATE_REF_RE.findall(binding["value"])
        if not refs:
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.value has no ${{NAME}} reference; use source static")
        if "${" in TEMPLATE_REF_RE.sub("", binding["value"]):
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.value carries a malformed ${{...}} placeholder")
    return source


def validate_descriptor(data, suite="acceptance"):
    _require_keys(data, ("schemaVersion", "service", "tests", "componentGovernance"),
                  ("schemaVersion", "service", "tests"), "descriptor")
    version = data["schemaVersion"]
    if version != 3:
        raise Halt("UNSUPPORTED_SCHEMA_VERSION",
                   f"descriptor.schemaVersion {version!r} is not supported; this engine reads 3")

    service = data["service"]
    if not isinstance(service, dict):
        raise Halt("DESCRIPTOR_INVALID", "descriptor.service must be a mapping")
    _require_keys(service, ("name", "archetype", "description"), ("name", "archetype"),
                  "descriptor.service")
    _string_field(service, "name", "descriptor.service", SLUG_RE)
    archetype = _string_field(service, "archetype", "descriptor.service")
    if archetype != "java-maven-azure":
        raise Halt("DESCRIPTOR_INVALID",
                   "descriptor.service.archetype must be java-maven-azure")
    if "description" in service:
        description = _string_field(service, "description", "descriptor.service")
        if len(description) > 200:
            raise Halt("DESCRIPTOR_INVALID",
                       "descriptor.service.description exceeds 200 characters, "
                       "the published schema maximum")
    if "componentGovernance" in data:
        validate_component_governance(data["componentGovernance"])

    tests = data["tests"]
    if not isinstance(tests, dict):
        raise Halt("DESCRIPTOR_INVALID", "descriptor.tests must be a mapping")
    if not tests:
        # Deploy only: the lane borrows, verifies the rollout and restores with no suite to run.
        return {
            "service": service["name"], "suite": None, "suites": {}, "suite_specs": {},
            "test_type": None,
            "test_dir": None, "arguments": [], "maven_arguments": [], "requirements": [],
            "bindings": {}, "sources": {},
            "key_vault_bindings": {}, "requires": {"loads": [], "groups": []},
            "dependencies": [], "forwards": [], "timeout_minutes": None, "callers": [],
        }
    if "acceptance" not in tests:
        raise Halt("MISSING_KEY", "descriptor.tests.acceptance is required")
    suites = {}
    for suite_name in tests:
        if not SUITE_NAME_RE.fullmatch(suite_name):
            raise Halt("DESCRIPTOR_INVALID",
                       f"descriptor.tests.{suite_name}: suite names are lowercase slugs")
        suites[suite_name] = _validate_suite(service["name"], suite_name, tests[suite_name])
    if suite not in suites:
        raise Halt("DESCRIPTOR_INVALID",
                   f"descriptor.tests declares no suite named '{suite}'; "
                   "declared: " + ", ".join(sorted(suites)))
    # The image keys its runner and virtual environment by path, so a shared path needs one spec.
    by_path = {}
    for name in sorted(suites):
        spec = (suites[name]["test_type"], suites[name]["requirements"])
        first, first_spec = by_path.setdefault(suites[name]["test_dir"], (name, spec))
        if spec != first_spec:
            raise Halt("DESCRIPTOR_INVALID",
                       f"descriptor.tests.{name} shares path '{suites[name]['test_dir']}' with "
                       f"tests.{first} but differs in type or requirements")
    contract = dict(suites[suite])
    contract["suite"] = suite
    contract["suites"] = {name: suites[name]["test_dir"] for name in sorted(suites)}
    contract["suite_specs"] = {
        name: {"path": suites[name]["test_dir"], "type": suites[name]["test_type"],
               "requirements": suites[name]["requirements"]}
        for name in sorted(suites)
    }
    contract["callers"] = sorted({
        source for spec in suites.values() for source in spec["sources"].values()
        if source in TOKEN_SOURCES
        or (ROLE_SOURCE_RE.fullmatch(source) and source.endswith(":token"))
    })
    return contract


def _validate_suite(service_name, suite_name, acceptance):
    if not isinstance(acceptance, dict):
        raise Halt("DESCRIPTOR_INVALID", f"descriptor.tests.{suite_name} must be a mapping")
    where = f"descriptor.tests.{suite_name}"
    _require_keys(
        acceptance,
        ("type", "path", "mavenArguments", "pytestArguments", "requirements", "bindings",
         "keyVaultBindings", "requires", "dependencies", "forwards", "timeoutMinutes"),
        ("type", "path"),
        where,
    )
    test_type = acceptance["type"]
    if test_type not in SUITE_TYPES:
        raise Halt("DESCRIPTOR_INVALID",
                   f"{where}.type must be one of: " + ", ".join(SUITE_TYPES))
    for other, keys in TYPE_KEYS.items():
        for key in keys:
            if other != test_type and key in acceptance:
                raise Halt("DESCRIPTOR_INVALID",
                           f"{where}.{key} is only valid for type {other}")
    for key in TYPE_FORBIDDEN[test_type]:
        if key in acceptance:
            raise Halt("DESCRIPTOR_INVALID", f"{where}.{key} is only valid for type maven")
    path = _string_field(acceptance, "path", where, PATH_RE)
    if ".." in path.split("/"):
        raise Halt("DESCRIPTOR_INVALID", f"{where}.path must stay inside the repository")

    arguments_key = TYPE_KEYS[test_type][0]
    arguments = acceptance.get(arguments_key, DEFAULT_ARGUMENTS[test_type])
    if not isinstance(arguments, list) or (test_type == "maven" and not arguments):
        raise Halt("DESCRIPTOR_INVALID", f"{where}.{arguments_key} must be a "
                   + ("non-empty list" if test_type == "maven" else "list"))
    for position, argument in enumerate(arguments):
        if not isinstance(argument, str) or not ARG_RE.fullmatch(argument):
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.{arguments_key}[{position}] must be one argv token "
                       "with no whitespace")

    requirements = []
    if test_type == "pytest":
        requirements = acceptance.get("requirements", ["requirements.txt"])
        if not isinstance(requirements, list) or not requirements:
            raise Halt("DESCRIPTOR_INVALID", f"{where}.requirements must be a non-empty list")
        for position, item in enumerate(requirements):
            if not isinstance(item, str) or not PATH_RE.fullmatch(item) \
                    or ".." in item.split("/"):
                raise Halt("DESCRIPTOR_INVALID",
                           f"{where}.requirements[{position}] must be a path inside the suite")
        if len(set(requirements)) != len(requirements):
            raise Halt("DESCRIPTOR_INVALID", f"{where}.requirements lists a file twice")

    bindings = acceptance.get("bindings", {})
    if not isinstance(bindings, dict):
        raise Halt("DESCRIPTOR_INVALID", f"{where}.bindings must be a mapping")
    sources = {}
    for name, binding in bindings.items():
        _env_name(name, f"{where}.bindings")
        sources[name] = _validate_binding(name, binding, f"{where}.bindings.{name}")

    for name, binding in bindings.items():
        if sources[name] != "template":
            continue
        for ref in TEMPLATE_REF_RE.findall(binding["value"]):
            if ref not in sources:
                raise Halt("TEMPLATE_REF",
                           f"{where}.bindings.{name} references undeclared binding '{ref}'")
            if sources[ref] == "template":
                raise Halt("TEMPLATE_REF",
                           f"{where}.bindings.{name} references template binding '{ref}'; "
                           "templates may only reference non-template bindings")
            if KEYVAULT_SOURCE_RE.fullmatch(sources[ref]):
                raise Halt("TEMPLATE_REF",
                           f"{where}.bindings.{name} references secret binding '{ref}'; "
                           "secrets stay leaf values")

    key_vault_bindings = acceptance.get("keyVaultBindings", {})
    if not isinstance(key_vault_bindings, dict):
        raise Halt("DESCRIPTOR_INVALID", f"{where}.keyVaultBindings must be a mapping")
    for name, secret in key_vault_bindings.items():
        _env_name(name, f"{where}.keyVaultBindings")
        if name in bindings:
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}: '{name}' is declared in both bindings and keyVaultBindings")
        if not isinstance(secret, str) or not SECRET_NAME_RE.fullmatch(secret):
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.keyVaultBindings.{name} must be a Key Vault secret name")

    requires = acceptance.get("requires", {})
    if not isinstance(requires, dict):
        raise Halt("DESCRIPTOR_INVALID", f"{where}.requires must be a mapping")
    _require_keys(requires, ("loads", "groups"), (), f"{where}.requires")
    requires = {
        "loads": _slug_list(requires.get("loads", []), f"{where}.requires.loads",
                            SLUG_RE, "load name"),
        "groups": _slug_list(requires.get("groups", []), f"{where}.requires.groups",
                             GROUP_RE, "group name"),
    }

    dependencies = _slug_list(acceptance.get("dependencies", []),
                              f"{where}.dependencies", SLUG_RE, "service slug")

    forwards = acceptance.get("forwards", [])
    if not isinstance(forwards, list):
        raise Halt("DESCRIPTOR_INVALID", f"{where}.forwards must be a list")
    for item in forwards:
        if not isinstance(item, str) or item not in FORWARD_NAMES:
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.forwards: '{item}' is not a forward target; "
                       "known: " + ", ".join(FORWARD_NAMES))
    if len(set(forwards)) != len(forwards):
        raise Halt("DESCRIPTOR_INVALID", f"{where}.forwards lists a target twice")

    for name, source in sources.items():
        forward = FORWARD_SOURCE_RE.fullmatch(source)
        if forward and forward.group(1) not in forwards:
            raise Halt("DESCRIPTOR_INVALID",
                       f"{where}.bindings.{name} binds forward '{forward.group(1)}', "
                       f"which {where}.forwards does not declare")

    timeout = acceptance.get("timeoutMinutes", 25)
    if isinstance(timeout, bool) or not isinstance(timeout, int) or not 1 <= timeout <= 180:
        raise Halt("DESCRIPTOR_INVALID", f"{where}.timeoutMinutes must be between 1 and 180")

    return {
        "service": service_name,
        "test_type": test_type,
        "test_dir": path,
        "arguments": arguments,
        "maven_arguments": arguments if test_type == "maven" else [],
        "requirements": requirements,
        "bindings": bindings,
        "sources": sources,
        "key_vault_bindings": key_vault_bindings,
        "requires": requires,
        "dependencies": dependencies,
        "forwards": forwards,
        "timeout_minutes": timeout,
    }


# ---------------------------------------------------------------------------
# Facts

def load_facts(path):
    try:
        with open(path, encoding="utf-8") as stream:
            facts = json.load(stream)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise Infra("FACTS_UNREADABLE", f"{path}: {error}")
    if not isinstance(facts, dict):
        raise Infra("FACTS_UNREADABLE", f"{path}: envelope is not a JSON object")
    api_version = facts.get("apiVersion", "")
    if api_version != FACTS_API_VERSION:
        raise Infra("FACTS_API_VERSION",
                    f"facts envelope declares {api_version!r}; this engine reads "
                    f"{FACTS_API_VERSION!r}")
    return facts


def _fact_at(facts, path):
    node = facts
    for depth, key in enumerate(path):
        if not isinstance(node, dict):
            raise Infra("FACTS_INVALID",
                        f"facts value at '{'.'.join(path[:depth])}' is not a mapping")
        if key not in node:
            return ""
        node = node[key]
    if not isinstance(node, str):
        # Absent reads as env-not-ready; present with the wrong type is a
        # producer contract failure and must not masquerade as unseeded.
        raise Infra("FACTS_INVALID",
                    f"facts value at '{'.'.join(path)}' is not a string")
    return node


def _require_printable_fact(kind, value):
    # Validate the raw fact before any normalization: a control character
    # inside a JSON string value is never accidental, and stripping it would
    # silently alter what the environment published.
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in value):
        raise Infra("UNSAFE_VALUE",
                    f"facts value for '{kind}' contains a control character")
    return value


def fact_value(facts, kind):
    if kind in PARTITION_FACT_KEYS:
        partitions = facts.get("partitions")
        if partitions is None:
            return ""
        if not isinstance(partitions, list):
            raise Infra("FACTS_INVALID", "facts value at 'partitions' is not a list")
        primary_entry = None
        for entry in partitions:
            if not isinstance(entry, dict):
                raise Infra("FACTS_INVALID",
                            "facts value at 'partitions[]' is not a mapping")
            primary = entry.get("primary", False)
            if not isinstance(primary, bool):
                raise Infra("FACTS_INVALID",
                            "facts value at 'partitions[].primary' is not a boolean")
            if primary:
                if primary_entry is not None:
                    raise Infra("FACTS_INVALID",
                                "facts declare more than one primary partition")
                primary_entry = entry
        if primary_entry is None:
            return ""
        value = primary_entry.get(PARTITION_FACT_KEYS[kind])
        if value is None:
            return ""
        if not isinstance(value, str):
            raise Infra(
                "FACTS_INVALID",
                f"facts value at 'partitions[].{PARTITION_FACT_KEYS[kind]}' "
                "is not a string",
            )
        return _require_printable_fact(kind, value).strip()
    return _require_printable_fact(kind, _fact_at(facts, FACT_PATHS[kind])).strip()


# ---------------------------------------------------------------------------
# Resolution

def _check_value_safe(name, value):
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in value):
        raise Infra("UNSAFE_VALUE",
                    f"resolved value for {name} contains a control character; "
                    "an env file cannot carry it")
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise Infra("UNSAFE_VALUE",
                    f"resolved value for {name} is not UTF-8 encodable; "
                    "an env file cannot carry it")


def check_agreement(facts, expect_gateway, expect_partition):
    checks = []
    pairs = (
        ("gateway", expect_gateway, fact_value(facts, "gateway")),
        ("partition", expect_partition, fact_value(facts, "partition")),
    )
    for kind, expected, published in pairs:
        if not expected or not published:
            continue
        left, right = expected, published
        if kind == "gateway":
            left, right = left.rstrip("/"), right.rstrip("/")
        if left != right:
            raise Infra("AGREEMENT_MISMATCH",
                        f"caller and facts disagree on {kind}: "
                        f"caller says {expected!r}, facts say {published!r}")
        checks.append(kind)
    return checks


def resolve(contract, facts, secrets, environ, forward_host=DEFAULT_FORWARD_HOST):
    resolved = {}
    missing = []

    def miss(name, reason):
        missing.append({"name": name, "reason": reason})

    # An unsupplied secret reads very differently when the environment never
    # published a vault to fetch it from; name that root cause in the miss.
    vault_hint = ("" if _fact_at(facts, VAULT_NAME_PATH).strip()
                  else " and facts publish no azure.keyvault to fetch it from")

    ordered = sorted(contract["bindings"])
    for name in ordered:
        if contract["sources"][name] == "template":
            continue
        binding = contract["bindings"][name]
        source = contract["sources"][name]
        override = environ.get(name, "")
        if override:
            resolved[name] = override
            continue
        keyvault = KEYVAULT_SOURCE_RE.fullmatch(source)
        forward = FORWARD_SOURCE_RE.fullmatch(source)
        role = ROLE_SOURCE_RE.fullmatch(source)
        if role:
            role_name, field = role.groups()
            service = contract["service"]
            entry = ("test_roles", service, role_name)
            where = ".".join(entry)
            caller = _require_printable_fact(source, _fact_at(facts, entry + ("caller",)))
            client_id = _require_printable_fact(
                source, _fact_at(facts, entry + ("client_id",))).strip()
            if caller and caller != "role":
                miss(name, f"source {source}: {where} is played by the {caller} caller, "
                           "not a role identity; bind source token for the deploy caller")
            elif field == "token":
                env_name = ROLE_TOKEN_ENV.format(role_name)
                if environ.get(env_name, ""):
                    resolved[name] = environ[env_name]
                else:
                    miss(name, f"source {source}: set {env_name} to the {service} {role_name} "
                               f"identity's bearer (spi token --role {service}:{role_name})")
            elif caller and client_id:
                resolved[name] = client_id
            else:
                miss(name, f"source {source}: the environment publishes no {service} "
                           f"{role_name} role identity ({where})")
        elif forward:
            target = facts.get("forwards", {}).get(forward.group(1)) \
                if isinstance(facts.get("forwards"), dict) else None
            port = target.get("port") if isinstance(target, dict) else None
            if not isinstance(port, int) or isinstance(port, bool):
                miss(name, f"the environment publishes no forward target for '{forward.group(1)}'")
            elif forward.group(2) == "host":
                resolved[name] = forward_host
            else:
                resolved[name] = str(port)
        elif keyvault:
            # kv_name is the vault entry's NAME from the descriptor, never a value.
            kv_name = keyvault.group(1)
            if kv_name in secrets:
                resolved[name] = secrets[kv_name]
            else:
                miss(name, f"Key Vault secret '{kv_name}' was not supplied{vault_hint}")
        elif source == "static":
            resolved[name] = binding["value"]
        elif source == "user":
            if "default" in binding:
                resolved[name] = binding["default"]
            else:
                miss(name, "source user: the caller must set this variable")
        elif source in TOKEN_SOURCES:
            env_name, who = TOKEN_SOURCES[source]
            if environ.get(env_name, ""):
                resolved[name] = environ[env_name]
            else:
                miss(name, f"source {source}: set {env_name} to {who}")
        else:
            base = fact_value(facts, source)
            if base and source == "gatewayHost":
                try:
                    host = urllib.parse.urlsplit(base).netloc
                except ValueError:
                    host = ""
                if not host:
                    raise Infra("FACTS_INVALID", f"facts value at 'base_url' has no host: {base!r}")
                base = host
            if base:
                if source == "gateway":
                    base = base.rstrip("/")
                resolved[name] = base + binding.get("suffix", "")
            elif "default" in binding:
                resolved[name] = binding["default"]
            else:
                miss(name, f"fact '{source}' is not published by this environment")

    for name in ordered:
        if contract["sources"][name] != "template":
            continue
        override = environ.get(name, "")
        if override:
            resolved[name] = override
            continue
        value = contract["bindings"][name]["value"]
        refs = TEMPLATE_REF_RE.findall(value)
        unresolved = sorted(set(ref for ref in refs if ref not in resolved))
        if unresolved:
            miss(name, "template references unresolved bindings: " + ", ".join(unresolved))
            continue
        resolved[name] = TEMPLATE_REF_RE.sub(lambda m: resolved[m.group(1)], value)

    for name in sorted(contract["key_vault_bindings"]):
        kv_name = contract["key_vault_bindings"][name]
        override = environ.get(name, "")
        if override:
            resolved[name] = override
        elif kv_name in secrets:
            resolved[name] = secrets[kv_name]
        else:
            miss(name, f"Key Vault secret '{kv_name}' was not supplied{vault_hint}")

    for name in sorted(resolved):
        _check_value_safe(name, resolved[name])
    return resolved, missing


def secret_names(contract):
    names = set(contract["key_vault_bindings"].values())
    for source in contract["sources"].values():
        keyvault = KEYVAULT_SOURCE_RE.fullmatch(source)
        if keyvault:
            names.add(keyvault.group(1))
    return sorted(names)


def load_secrets(path):
    if not path:
        return {}
    try:
        with open(path, encoding="utf-8") as stream:
            secrets = json.load(stream)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise Infra("SECRETS_UNREADABLE", f"{path}: {error}")
    if not isinstance(secrets, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in secrets.items()
    ):
        raise Infra("SECRETS_UNREADABLE",
                    f"{path}: expected a JSON object of secret name to value")
    return secrets


# ---------------------------------------------------------------------------
# Entry point

def forward_targets(contract, facts):
    """The published target for each forward the suite declares, and the names
    the environment does not publish. A malformed target is an infra failure."""
    published = facts.get("forwards", {}) if isinstance(facts, dict) else {}
    if not isinstance(published, dict):
        raise Infra("FACTS_MALFORMED", "facts.forwards must be an object")
    targets, unpublished = [], []
    for name in contract["forwards"]:
        target = published.get(name)
        if target is None:
            unpublished.append(name)
            continue
        if not isinstance(target, dict):
            raise Infra("FACTS_MALFORMED", f"facts.forwards.{name} must be an object")
        namespace, pod, port = target.get("namespace"), target.get("pod"), target.get("port")
        if not (isinstance(namespace, str) and K8S_NAME_RE.fullmatch(namespace)
                and isinstance(pod, str) and K8S_SUBDOMAIN_RE.fullmatch(pod)
                and isinstance(port, int) and not isinstance(port, bool)
                and 1 <= port <= 65535):
            raise Infra("FACTS_MALFORMED",
                        f"facts.forwards.{name} needs a namespace, a pod, and a port")
        targets.append({"name": name, "namespace": namespace, "pod": pod, "port": port})
    return targets, unpublished


def build_report(mode, contract, facts, resolved, missing, agreement, forwards=()):
    return {
        "engine_version": ENGINE_VERSION,
        "report_schema": REPORT_SCHEMA,
        "mode": mode,
        "service": contract["service"],
        "contract": {
            "suite": contract["suite"],
            "suites": contract["suites"],
            "suite_specs": contract["suite_specs"],
            "test_type": contract["test_type"],
            "test_dir": contract["test_dir"],
            "arguments": contract["arguments"],
            "maven_arguments": contract["maven_arguments"],
            "requirements": contract["requirements"],
            "timeout_minutes": contract["timeout_minutes"],
            "requires": contract["requires"],
            "dependencies": contract["dependencies"],
            "forwards": contract["forwards"],
            "callers": contract["callers"],
        },
        "forwards": list(forwards),
        "key_vault": {
            "vault": _require_printable_fact(
                "keyvault", _fact_at(facts, VAULT_NAME_PATH)).strip(),
            "secret_names": secret_names(contract),
        },
        "agreement_checked": agreement,
        "resolved_names": sorted(resolved),
        "missing": missing,
        "error": None,
    }


def write_report(path, report):
    if not path:
        return
    with open(path, "w", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")


def write_env_file(path, resolved):
    # The file can carry secrets: create it owner-only and never write through
    # a symlink planted at the path. O_NOFOLLOW and fchmod are POSIX-only, so
    # elsewhere an islink pre-check keeps the refusal typed.
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    if not nofollow and os.path.islink(path):
        raise Infra("ENV_FILE_SYMLINK",
                    f"{path} is a symlink; refusing to write secret values "
                    "through it")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | nofollow
    try:
        fd = os.open(path, flags, 0o600)
    except OSError as error:
        if error.errno in (errno.ELOOP, errno.EMLINK):
            raise Infra("ENV_FILE_SYMLINK",
                        f"{path} is a symlink; refusing to write secret values "
                        "through it")
        raise
    if hasattr(os, "fchmod"):
        os.fchmod(fd, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        for name in sorted(resolved):
            stream.write(f"{name}={resolved[name]}\n")


def discard_env_file(path):
    # A failed resolution must not leave an earlier run's env file for the
    # caller to consume as if it were this run's answer.
    try:
        os.remove(path)
    except OSError:
        pass


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--descriptor", required=True)
    parser.add_argument("--facts", default="")
    parser.add_argument("--mode", choices=("bind", "run"), default="")
    parser.add_argument("--env-file", default="")
    parser.add_argument("--secrets", default="")
    parser.add_argument("--expect-gateway", default="")
    parser.add_argument("--expect-partition", default="")
    parser.add_argument("--report", default="")
    parser.add_argument("--suite", default="acceptance",
                        help="which descriptor.tests suite to resolve (default: acceptance)")
    parser.add_argument("--forward-host", default=DEFAULT_FORWARD_HOST,
                        help="the host a forward:<target>:host binding resolves to "
                             f"(default: {DEFAULT_FORWARD_HOST})")
    parser.add_argument("--contract-only", action="store_true",
                        help="validate the descriptor and report the contract; "
                             "no facts, no resolution, no env file")
    args = parser.parse_args(argv)
    if not HOSTNAME_RE.fullmatch(args.forward_host):
        parser.error("--forward-host must be a hostname")
    if args.contract_only:
        args.mode = "contract-only"
    elif not (args.mode and args.facts and args.env_file):
        parser.error("--mode, --facts and --env-file are required unless --contract-only")
    # An output aliasing another output or an input would overwrite what this
    # run reads, or delete it in the failure cleanup. Only paths in play are
    # checked; contract-only runs carry no env file and may carry no facts.
    if args.report and args.env_file and \
            os.path.realpath(args.report) == os.path.realpath(args.env_file):
        parser.error("--report and --env-file must name different paths")
    outputs = ([("--env-file", args.env_file)] if args.env_file else []) + (
        [("--report", args.report)] if args.report else [])
    inputs = [("--descriptor", args.descriptor)] + (
        [("--facts", args.facts)] if args.facts else []) + (
        [("--secrets", args.secrets)] if args.secrets else [])
    for out_flag, out_path in outputs:
        for in_flag, in_path in inputs:
            if os.path.realpath(out_path) == os.path.realpath(in_path):
                parser.error(f"{out_flag} must not name the same file as {in_flag}")

    report = None
    try:
        try:
            with open(args.descriptor, encoding="utf-8") as stream:
                descriptor_text = stream.read()
        except (OSError, UnicodeDecodeError) as error:
            raise Halt("DESCRIPTOR_UNREADABLE", f"{args.descriptor}: {error}")
        contract = validate_descriptor(parse_descriptor_yaml(descriptor_text), args.suite)
        if args.contract_only:
            report = build_report(args.mode, contract, {}, {}, [], [])
            write_report(args.report, report)
            print(f"contract validated for service '{contract['service']}' "
                  f"(suite: {contract['test_dir'] or 'none, deploy only'})")
            return 0
        if not contract["suites"]:
            raise Halt("DESCRIPTOR_INVALID",
                       "descriptor.tests is empty (deploy only); there is no suite to resolve")
        facts = load_facts(args.facts)
        secrets = load_secrets(args.secrets)
        agreement = check_agreement(facts, args.expect_gateway, args.expect_partition)
        resolved, missing = resolve(contract, facts, secrets, os.environ, args.forward_host)
        forwards, unpublished = forward_targets(contract, facts)
        report = build_report(args.mode, contract, facts, resolved, missing, agreement, forwards)

        if unpublished and args.mode == "run":
            raise EnvNotReady("the environment publishes no forward target for: "
                              + ", ".join(unpublished))
        if missing and args.mode == "run":
            names = ", ".join(entry["name"] for entry in missing)
            raise EnvNotReady(f"unresolved required bindings: {names}")
        for name in unpublished:
            print(f"warning: forward {name}: the environment publishes no target",
                  file=sys.stderr)

        for entry in missing:
            print(f"warning: {entry['name']}: {entry['reason']}", file=sys.stderr)
        try:
            write_env_file(args.env_file, resolved)
            write_report(args.report, report)
        except (OSError, UnicodeError) as error:
            # Keep the exit-code contract: a full disk or missing parent is an
            # infra failure (4), and the cleanup below discards any partial file.
            raise Infra("OUTPUT_UNWRITABLE", str(error)) from error
        print(f"resolved {len(resolved)} bindings for service "
              f"'{contract['service']}' ({args.mode} mode"
              + (f", {len(missing)} missing" if missing else "") + ")")
        return 0
    except (Halt, EnvNotReady, Infra) as error:
        if report is None:
            report = {
                "engine_version": ENGINE_VERSION,
                "report_schema": REPORT_SCHEMA,
                "mode": args.mode,
                "error": None,
            }
        category = {Halt: "descriptor", EnvNotReady: "env-not-ready",
                    Infra: "infra"}[type(error)]
        report["error"] = {"category": category, "code": error.code,
                          "detail": error.detail}
        discard_env_file(args.env_file)
        try:
            write_report(args.report, report)
        except OSError:
            pass
        print(f"error: {error}", file=sys.stderr)
        return {"descriptor": 2, "env-not-ready": 3, "infra": 4}[category]


if __name__ == "__main__":
    sys.exit(main())
