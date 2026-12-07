#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "python-docx==1.2.0",
#     "openpyxl==3.1.5",
#     "python-pptx==1.0.2",
# ]
# ///
"""Pseudonymize a customer folder and restore it with a reversible mapping.

Layout, relative to the root folder:

    originelen/   the confidential input, never leaves the machine
    pseudo/       the pseudonymized copy, the only folder that may be shared
    depseudo/     pseudo/ with the real values restored
    mapping.json  real value -> fake token, confidential
    names.txt     forced names, one per line: ``Name`` or ``Name=Replacement``

The engine is a port of the Vomit pseudonymization engine: a deterministic
regex scanner, stable tokens with counters, longest-match-first replacement
and a reversed mapping for restore. Runs offline.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import zipfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

MAPPING_FILE = "mapping.json"
NAMES_FILE = "names.txt"
DEFAULT_ORIGINALS = "originelen"
DEFAULT_PSEUDO = "pseudo"
DEFAULT_DEPSEUDO = "depseudo"

TEXT_EXTENSIONS = frozenset(
    {
        ".adoc",
        ".bat",
        ".bicep",
        ".bicepparam",
        ".cfg",
        ".cmd",
        ".conf",
        ".config",
        ".cs",
        ".csproj",
        ".css",
        ".csv",
        ".dockerfile",
        ".env",
        ".fs",
        ".fsproj",
        ".go",
        ".hcl",
        ".htm",
        ".html",
        ".ini",
        ".java",
        ".js",
        ".json",
        ".jsx",
        ".kt",
        ".markdown",
        ".md",
        ".php",
        ".properties",
        ".props",
        ".ps1",
        ".psm1",
        ".py",
        ".rb",
        ".rst",
        ".sh",
        ".sln",
        ".sql",
        ".targets",
        ".text",
        ".tf",
        ".tfvars",
        ".toml",
        ".tpl",
        ".ts",
        ".tsv",
        ".tsx",
        ".txt",
        ".vb",
        ".vbproj",
        ".xml",
        ".yaml",
        ".yml",
    }
)
TEXT_NAMES = frozenset({"Dockerfile", "Makefile", ".env"})
SKIP_DIRS = frozenset(
    {
        ".git",
        ".next",
        ".terraform",
        ".terragrunt-cache",
        "bin",
        "build",
        "coverage",
        "dist",
        "node_modules",
        "obj",
        "vendor",
    }
)

TOKEN_CHARS = r"A-Za-z0-9_.-"
TOKEN_RE = re.compile(rf"^[{TOKEN_CHARS}]+$")


# --- token shapes ----------------------------------------------------------


def _guid(n: int) -> str:
    return f"00000000-0000-4000-8000-{n:012d}"[-36:]


def _ip(n: int) -> str:
    return f"10.254.{n // 250}.{n % 250 + 1}"


def _parse_ip(value: str) -> int | None:
    match = re.fullmatch(r"10\.254\.(\d+)\.(\d+)", value)
    if not match:
        return None
    return int(match.group(1)) * 250 + int(match.group(2)) - 1


def _parse_group(pattern: str) -> Callable[[str], int | None]:
    compiled = re.compile(pattern)

    def parse(value: str) -> int | None:
        match = compiled.fullmatch(value)
        return int(match.group(1)) if match else None

    return parse


@dataclass(frozen=True)
class Shape:
    """How a category formats its fake token and recovers the counter."""

    fmt: Callable[[int], str]
    parse: Callable[[str], int | None]


SHAPES: dict[str, Shape] = {
    "email": Shape(
        lambda n: f"user{n:03d}@example.com", _parse_group(r"user(\d+)@example\.com")
    ),
    "ip": Shape(_ip, _parse_ip),
    "uuid": Shape(_guid, _parse_group(r"00000000-0000-4000-8000-(\d{12})")),
    "azureResourceId": Shape(
        lambda n: (
            f"/subscriptions/{_guid(n)}/resourceGroups/rg-example-{n}"
            f"/providers/Microsoft.Example/resources/example-{n}"
        ),
        _parse_group(
            r"/subscriptions/[0-9a-f-]{36}/resourceGroups/rg-example-(\d+)/.*"
        ),
    ),
    "awsArn": Shape(
        lambda n: f"arn:aws:service:region:000000000000:resource/example-{n}",
        _parse_group(r"arn:aws:service:region:000000000000:resource/example-(\d+)"),
    ),
    "awsAccount": Shape(lambda n: f"{n:012d}", _parse_group(r"(\d{12})")),
    "url": Shape(
        lambda n: f"https://example{n}.invalid",
        _parse_group(r"https://example(\d+)\.invalid"),
    ),
    "domain": Shape(
        lambda n: f"example{n}.internal", _parse_group(r"example(\d+)\.internal")
    ),
    "cidr": Shape(
        lambda n: f"10.254.{n % 200}.0/24", _parse_group(r"10\.254\.(\d+)\.0/24")
    ),
    "adoOrg": Shape(lambda n: f"ado-org-{n:03d}", _parse_group(r"ado-org-(\d+)")),
    "adoProject": Shape(
        lambda n: f"ado-project-{n:03d}", _parse_group(r"ado-project-(\d+)")
    ),
    "adoRepo": Shape(lambda n: f"ado-repo-{n:03d}", _parse_group(r"ado-repo-(\d+)")),
    "adoPipeline": Shape(
        lambda n: f"ado-pipeline-{n:03d}", _parse_group(r"ado-pipeline-(\d+)")
    ),
    "serviceConnection": Shape(
        lambda n: f"service-connection-{n:03d}",
        _parse_group(r"service-connection-(\d+)"),
    ),
    "variableGroup": Shape(
        lambda n: f"variable-group-{n:03d}", _parse_group(r"variable-group-(\d+)")
    ),
    "connectionString": Shape(
        lambda n: f"FAKE_CONNECTION_STRING_{n:04d}",
        _parse_group(r"FAKE_CONNECTION_STRING_(\d+)"),
    ),
    "database": Shape(lambda n: f"database_{n:03d}", _parse_group(r"database_(\d+)")),
    "package": Shape(
        lambda n: f"example.package{n:03d}", _parse_group(r"example\.package(\d+)")
    ),
    "namespace": Shape(
        lambda n: f"Example.App{n:03d}", _parse_group(r"Example\.App(\d+)")
    ),
    "k8sNamespace": Shape(
        lambda n: f"namespace-{n:03d}", _parse_group(r"namespace-(\d+)")
    ),
    "customer": Shape(lambda n: f"Customer-{n:03d}", _parse_group(r"Customer-(\d+)")),
    "dockerImage": Shape(
        lambda n: f"registry.example.invalid/app/image-{n:03d}:latest",
        _parse_group(r"registry\.example\.invalid/app/image-(\d+):latest"),
    ),
    "registry": Shape(
        lambda n: f"registry{n:03d}.example.invalid",
        _parse_group(r"registry(\d+)\.example\.invalid"),
    ),
    "keyVault": Shape(
        lambda n: f"kv-example-{n:03d}", _parse_group(r"kv-example-(\d+)")
    ),
    "storageAccount": Shape(
        lambda n: f"stexample{n:03d}", _parse_group(r"stexample(\d+)")
    ),
    "secret": Shape(
        lambda n: f"FAKE_SECRET_{n:04d}", _parse_group(r"FAKE_SECRET_(\d+)")
    ),
    "resource": Shape(lambda n: f"resource-{n:03d}", _parse_group(r"resource-(\d+)")),
}
CUSTOMER_FAKE_RE = re.compile(r"^Customer-\d+$")


def category_of_fake(fake: str) -> str | None:
    """Return the category whose token shape produced ``fake``, else None."""
    for category, shape in SHAPES.items():
        if shape.parse(fake) is not None:
            return category
    return None


# --- skip rules ------------------------------------------------------------

STRUCTURAL = frozenset(
    s.lower()
    for s in (
        "apiVersion",
        "kind",
        "metadata",
        "spec",
        "status",
        "data",
        "stringData",
        "name",
        "namespace",
        "namespaces",
        "namespaceSelector",
        "podSelector",
        "matchLabels",
        "matchExpressions",
        "selector",
        "labels",
        "annotations",
        "roleRef",
        "subjects",
        "subject",
        "apiGroup",
        "resource",
        "resources",
        "verbs",
        "cluster",
        "clusterResourceWhitelist",
        "namespaceResourceBlacklist",
        "destination",
        "destinations",
        "source",
        "sources",
        "project",
        "basename",
        "basenameNormalized",
        "path",
        "server",
        "repoURL",
        "targetRevision",
        "cpu",
        "memory",
        "limits",
        "requests",
        "regexp",
        "regex",
        "Chart",
        "Chart.yaml",
        "version",
        "appVersion",
        "description",
        "Values",
        "Release",
        "Template",
        "Files",
        "Capabilities",
    )
)
STRUCTURAL_PREFIX_RE = re.compile(
    r"^(metadata|spec|status|data|stringData|path|roleRef|subjects?)\."
)
KEYWORD_RE = re.compile(
    r"^(true|false|null|none|default|latest|main|master|dev|test|prod|stage|staging)$",
    re.I,
)
PLACEHOLDER_RE = re.compile(
    r"^(example|fake|placeholder|changeme|redacted|dummy)", re.I
)
MAX_LENGTH = {"secret": 10000, "connectionString": 2000}


def is_structural(value: str) -> bool:
    value = value.strip()
    return value.lower() in STRUCTURAL or bool(STRUCTURAL_PREFIX_RE.match(value))


def should_skip(value: str, category: str = "resource") -> bool:
    """True when ``value`` must not enter the mapping."""
    value = value.strip()
    if len(value) < 3 or len(value) > MAX_LENGTH.get(category, 1000):
        return True
    if is_structural(value):
        return True
    if "${" in value or value.startswith(("var.", "local.", "data.")):
        return True
    if KEYWORD_RE.match(value) or PLACEHOLDER_RE.match(value):
        return True
    if value.startswith("10.254.") or value.startswith("00000000-0000-4000-8000-"):
        return True
    return category_of_fake(value) is not None


# --- mapping ---------------------------------------------------------------


class Mapping:
    """Real value -> fake token. Flat JSON on disk, Vomit compatible."""

    def __init__(self) -> None:
        self.real_to_fake: dict[str, str] = {}
        self.counters: dict[str, int] = {}
        self.corpus = ""

    @classmethod
    def load(cls, path: Path) -> Mapping:
        mapping = cls()
        if not path.exists():
            return mapping
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise SystemExit(f"error: {path} is not a JSON object")
        for real, fake in raw.items():
            if not isinstance(real, str) or not isinstance(fake, str):
                continue
            real, fake = real.strip(), fake.strip()
            if not real or not fake or is_structural(real):
                continue
            mapping.real_to_fake[real] = fake
        mapping._rebuild_counters()
        return mapping

    def save(self, path: Path) -> None:
        path.write_text(
            json.dumps(self.real_to_fake, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    def _rebuild_counters(self) -> None:
        self.counters = {}
        for fake in self.real_to_fake.values():
            for category, shape in SHAPES.items():
                n = shape.parse(fake)
                if n is not None:
                    self.counters[category] = max(self.counters.get(category, 0), n)

    @property
    def fakes(self) -> set[str]:
        return set(self.real_to_fake.values())

    def new_fake(self, category: str) -> str:
        shape = SHAPES[category]
        used = self.fakes
        n = self.counters.get(category, 0)
        for _ in range(100000):
            n += 1
            fake = shape.fmt(n)
            if fake not in used and fake not in self.corpus:
                self.counters[category] = n
                return fake
        raise SystemExit(f"error: no free token left for category {category}")

    def add(self, value: str, category: str) -> bool:
        """Map ``value`` to a new token. Returns True when it was new."""
        real = value.strip()
        if real in self.real_to_fake or should_skip(real, category):
            return False
        self.real_to_fake[real] = self.new_fake(category)
        return True

    def set(self, real: str, fake: str) -> None:
        self.real_to_fake[real] = fake
        self._rebuild_counters()

    def ordered_keys(self) -> list[str]:
        return sorted(self.real_to_fake, key=len, reverse=True)

    def by_category(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for fake in self.real_to_fake.values():
            category = category_of_fake(fake) or "custom"
            counts[category] = counts.get(category, 0) + 1
        return dict(sorted(counts.items()))


# --- forced names ----------------------------------------------------------


@dataclass(frozen=True)
class Name:
    real: str
    replacement: str | None


def read_names(path: Path) -> list[Name]:
    """Parse names.txt: one ``Name`` or ``Name=Replacement`` per line."""
    if not path.exists():
        return []
    names: list[Name] = []
    seen: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        real, _, replacement = line.partition("=")
        real, replacement = real.strip(), replacement.strip()
        if not real or real in seen:
            continue
        seen.add(real)
        names.append(Name(real, replacement or None))
    return names


def seed_names(mapping: Mapping, names: list[Name]) -> set[str]:
    """Force names into the mapping. Returns the forced real values."""
    keys: set[str] = set()
    for name in names:
        keys.add(name.real)
        if name.replacement:
            mapping.set(name.real, name.replacement)
        elif name.real not in mapping.real_to_fake:
            mapping.real_to_fake[name.real] = mapping.new_fake("customer")
    return keys


def _case_fake(mapping: Mapping, variant: str, replacement: str | None) -> str:
    """Pick a token for a case variant of a forced name, unique and unused."""
    if replacement:
        for candidate in (replacement.upper(), replacement.lower()):
            same_case = candidate == (
                variant.upper() if variant.isupper() else variant.lower()
            )
            if (
                same_case
                and candidate != replacement
                and candidate not in mapping.fakes
                and candidate not in mapping.corpus
            ):
                return candidate
    return mapping.new_fake("customer")


def seed_variants(mapping: Mapping, names: list[Name], text: str) -> None:
    """Map each other spelling of a forced name as its own entry.

    Matching is exact (case-sensitive), so each spelling needs its own token
    to come back unchanged on restore.
    """
    for name in names:
        pattern = re.compile(
            rf"(?<![A-Za-z0-9]){re.escape(name.real)}(?![A-Za-z0-9])", re.I
        )
        for variant in sorted(set(pattern.findall(text))):
            if variant not in mapping.real_to_fake:
                mapping.real_to_fake[variant] = _case_fake(
                    mapping, variant, name.replacement
                )


# --- scanner ---------------------------------------------------------------


def _collect(regex: re.Pattern[str], content: str, group: int = 0) -> Iterator[str]:
    for match in regex.finditer(content):
        value = match.group(group)
        if value:
            yield value


R = re.compile
SCAN_RULES: list[tuple[re.Pattern[str], str, int]] = [
    (R(r"(?<![:/])\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), "email", 0),
    (
        R(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"),
        "ip",
        0,
    ),
    (
        R(
            r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)"
            r"/(?:[0-9]|[12]\d|3[0-2])\b"
        ),
        "cidr",
        0,
    ),
    (
        R(
            r"\b[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\b",
            re.I,
        ),
        "uuid",
        0,
    ),
    (R(r"/subscriptions/[0-9a-f-]{36}/[^\s\"'`<>),]+", re.I), "azureResourceId", 0),
    (R(r"\barn:aws[a-z-]*:[^:\s\"'`]+:[^:\s\"'`]*:\d{12}:[^\s\"'`<>]+"), "awsArn", 0),
    (
        R(r"\b(?:aws_)?account(?:_id)?\s*[:=]\s*[\"'](\d{12})[\"']", re.I),
        "awsAccount",
        1,
    ),
    (R(r"\bhttps?://[^\s\"'`<>]+", re.I), "url", 0),
    (
        R(
            r"\b(?:password|passwd|pwd|secret|token|api[_-]?key|client[_-]?secret"
            r"|access[_-]?key|private[_-]?key)\b\s*[:=]\s*[\"']([^\"'\n]{6,})[\"']",
            re.I,
        ),
        "secret",
        1,
    ),
    (R(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"), "secret", 0),
    (
        R(
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?"
            r"-----END [A-Z ]*PRIVATE KEY-----"
        ),
        "secret",
        0,
    ),
    (
        R(
            r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqps?|sqlserver)"
            r"://[^\s\"'`<>]+",
            re.I,
        ),
        "connectionString",
        0,
    ),
    (
        R(
            r"[\"']((?=[^\"'\n]*(?:Server|Data Source|Host|Database|Initial Catalog"
            r"|User Id|Username|Password|AccountKey|SharedAccessKey"
            r"|DefaultEndpointsProtocol|Endpoint=sb://))[^\"'\n;=]+=[^\"'\n]{12,})[\"']",
            re.I,
        ),
        "connectionString",
        1,
    ),
    (
        R(
            r"\b(?:database|database_name|db_name|initial catalog)\b\s*[:=]\s*"
            r"[\"']([^\"'\n]{3,})[\"']",
            re.I,
        ),
        "database",
        1,
    ),
    (
        R(
            r"\b(?:username|user_id|user id|db_user|database_user)\b\s*[:=]\s*"
            r"[\"']([^\"'\n]{3,})[\"']",
            re.I,
        ),
        "resource",
        1,
    ),
    (R(r"https://([a-z0-9-]{3,24})\.vault\.azure\.net\b", re.I), "keyVault", 1),
    (
        R(
            r"\b([a-z0-9]{3,24})\.(?:blob|queue|table|file|dfs)\.core\.windows\.net\b",
            re.I,
        ),
        "storageAccount",
        1,
    ),
    (
        R(
            r"\b(?:APPINSIGHTS_INSTRUMENTATIONKEY|APPLICATIONINSIGHTS_CONNECTION_STRING"
            r"|InstrumentationKey)\b\s*[:=]\s*[\"']([^\"'\n]{6,})[\"']",
            re.I,
        ),
        "secret",
        1,
    ),
    (
        R(
            r"\b(?:AZURE_CLIENT_ID|AZURE_TENANT_ID|AZURE_SUBSCRIPTION_ID|client_id"
            r"|tenant_id|subscription_id)\b\s*[:=]\s*[\"']([0-9a-f-]{36})[\"']",
            re.I,
        ),
        "uuid",
        1,
    ),
    (
        R(
            r"\b(?:id|spn|uami|umi|mi|app|ag|sg|rg|vnet|snet|nsg|rt|pip|kv|st|sa|acr"
            r"|aks|aro|vm|nic|lb|fw|dns|zone|quay|devhub|backstage|argocd|eso)"
            r"-[a-z0-9][a-z0-9-]{2,}\b",
            re.I,
        ),
        "resource",
        0,
    ),
    (
        R(
            r"\b[a-z0-9][a-z0-9-]{1,}\.(?:apps|api)\.[a-z0-9-]+(?:\.[a-z0-9-]+)+\b",
            re.I,
        ),
        "domain",
        0,
    ),
    (
        R(
            r"\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
            r"(?:internal|local|corp|lan|fx|cloud|dev|test|example|invalid)\b",
            re.I,
        ),
        "domain",
        0,
    ),
]
DEV_AZURE_RE = R(r"https://dev\.azure\.com/([^/\s\"'`?#]+)/([^/\s\"'`?#]+)", re.I)
VISUAL_STUDIO_RE = R(
    r"https://([^./\s\"'`?#]+)\.visualstudio\.com/([^/\s\"'`?#]+)", re.I
)
ADO_FILE_RE = R(r"azuredevops_|dev\.azure\.com|visualstudio\.com", re.I)
ADO_BLOCK_RE = R(
    r"\b(?:resource|data)\s+\"(azuredevops_[^\"]+)\"\s+\"([^\"]+)\"\s*\{([\s\S]*?)"
    r"(?=\n\s*(?:resource|data)\s+\"|\n\s*}\s*$|$)",
    re.I,
)
ADO_NAME_RE = R(r"\bname\s*=\s*\"([^\"\n]{3,})\"", re.I)
ADO_VALUE_RE = R(
    r"\b(name|project_name|repository_name|repo_name|pipeline_name"
    r"|service_endpoint_name|service_connection_name|variable_group_name"
    r"|agent_pool_name|feed_name|environment_name)\s*=\s*\"([^\"\n]{3,})\"",
    re.I,
)
ADO_LABEL_RE = R(r"\b(?:resource|data)\s+\"azuredevops_[^\"]+\"\s+\"([^\"]+)\"", re.I)
IAC_NAME_RE = R(
    r"\b(?:resource_group_name|key_vault_name|storage_account_name|server_name"
    r"|hostname|host_name|database_name|workspace_name)\s*=\s*\"([^\"\n]{3,})\"",
    re.I,
)
DOTNET_FILE_RE = R(
    r"\.(cs|fs|vb|csproj|fsproj|vbproj|sln|props|targets|config|json)$", re.I
)
DOTNET_RULES: list[tuple[re.Pattern[str], str, int]] = [
    (R(r"\bnamespace\s+([A-Z][A-Za-z0-9_]*(?:\.[A-Z][A-Za-z0-9_]*)+)"), "namespace", 1),
    (
        R(
            r"<(?:RootNamespace|AssemblyName|PackageId|Product|Company)>([^<]{3,})"
            r"</(?:RootNamespace|AssemblyName|PackageId|Product|Company)>",
            re.I,
        ),
        "package",
        1,
    ),
    (R(r"<UserSecretsId>([^<]{6,})</UserSecretsId>", re.I), "secret", 1),
    (
        R(
            r"[\"'](?:ConnectionStrings:[^\"']+|DefaultConnection|ApplicationInsights:[^\"']+)"
            r"[\"']\s*[:=]\s*[\"']([^\"'\n]{6,})[\"']",
            re.I,
        ),
        "connectionString",
        1,
    ),
    (
        R(
            r"^\s*(?:Project\([^)]*\)\s*=\s*)?\"([^\"]{3,})\",\s*\"[^\"]+\.(?:csproj|fsproj|vbproj)\"",
            re.I | re.M,
        ),
        "package",
        1,
    ),
]
PYTHON_FILE_RE = R(r"\.(py|toml|ini|env|yaml|yml|json)$|requirements\.txt$", re.I)
PYTHON_RULES: list[tuple[re.Pattern[str], str, int]] = [
    (
        R(
            r"\b(?:SECRET_KEY|DATABASE_URL|REDIS_URL|CELERY_BROKER_URL|BROKER_URL"
            r"|SQLALCHEMY_DATABASE_URI)\s*=\s*[\"']([^\"'\n]{6,})[\"']"
        ),
        "secret",
        1,
    ),
    (R(r"\bDJANGO_SETTINGS_MODULE\s*=\s*[\"']([^\"'\n]{3,})[\"']"), "namespace", 1),
    (R(r"^\s*name\s*=\s*[\"']([A-Za-z0-9_.-]{3,})[\"']", re.I | re.M), "package", 1),
    (
        R(
            r"\bsetup\s*\([\s\S]*?\bname\s*=\s*[\"']([A-Za-z0-9_.-]{3,})[\"']",
            re.I | re.M,
        ),
        "package",
        1,
    ),
]
K8S_FILE_RE = R(r"apiVersion\s*:|kind\s*:|helm\.sh|containers\s*:|ingress", re.I)
K8S_RULES: list[tuple[re.Pattern[str], str, int]] = [
    (
        R(r"^\s*namespace\s*:\s*[\"']?([A-Za-z0-9_.-]{3,})[\"']?", re.I | re.M),
        "k8sNamespace",
        1,
    ),
    (R(r"^\s*name\s*:\s*[\"']?([A-Za-z0-9_.-]{3,})[\"']?", re.I | re.M), "resource", 1),
    (R(r"^\s*host\s*:\s*[\"']?([^\"'\s]+)[\"']?", re.I | re.M), "domain", 1),
]
K8S_IMAGE_RE = R(r"^\s*image\s*:\s*[\"']?([^\"'\s]+)[\"']?", re.I | re.M)
DOCKER_FROM_RE = R(r"^\s*FROM\s+([^\s]+)(?:\s+AS\s+\S+)?\s*$", re.I | re.M)
DOCKER_IMAGE_RE = R(
    r"\b(?:image|container_image|docker_image)\s*[:=]\s*[\"']?([^\"'\s]+/[^\"'\s]+(?::[^\"'\s]+)?)[\"']?",
    re.I,
)
PUBLIC_DOMAIN_RE = R(
    r"\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
    r"(?:com|net|org|io|dev|cloud|local|internal|corp|nl|be|de|fr|uk|us|fx)\b",
    re.I,
)


def _ado_category(key: str) -> str:
    for needle, category in (
        ("project", "adoProject"),
        ("repo", "adoRepo"),
        ("pipeline", "adoPipeline"),
        ("service", "serviceConnection"),
        ("variable_group", "variableGroup"),
    ):
        if needle in key:
            return category
    return (
        "resource"
        if key in {"agent_pool_name", "feed_name", "environment_name"}
        else "adoProject"
    )


def _ado_block_category(block_type: str) -> str:
    for needle, category in (
        ("git_repository", "adoRepo"),
        ("build_definition", "adoPipeline"),
        ("pipeline", "adoPipeline"),
        ("serviceendpoint", "serviceConnection"),
        ("variable_group", "variableGroup"),
        ("project", "adoProject"),
    ):
        if needle in block_type:
            return category
    return "resource"


def scan(content: str, rel_path: str, mapping: Mapping) -> int:
    """Add every entity found in ``content`` to the mapping. Returns new count."""
    added = 0

    def add(value: str, category: str) -> None:
        nonlocal added
        if category == "url":
            value = value.rstrip(".,;:!?)]}")
        if mapping.add(value, category):
            added += 1

    def add_image(value: str) -> None:
        add(value, "dockerImage")
        registry = value.split("/")[0]
        if re.search(r"[.:]", registry) and "://" not in registry:
            add(registry, "registry")

    def run(rules: list[tuple[re.Pattern[str], str, int]]) -> None:
        for regex, category, group in rules:
            for value in _collect(regex, content, group):
                add(value, category)

    run(SCAN_RULES)

    for regex in (DEV_AZURE_RE, VISUAL_STUDIO_RE):
        for match in regex.finditer(content):
            add(match.group(1), "adoOrg")
            add(match.group(2), "adoProject")

    if ADO_FILE_RE.search(content):
        for match in ADO_BLOCK_RE.finditer(content):
            add(match.group(2), "resource")
            name = ADO_NAME_RE.search(match.group(3) or "")
            if name:
                add(name.group(1), _ado_block_category(match.group(1).lower()))
        for match in ADO_VALUE_RE.finditer(content):
            add(match.group(2), _ado_category(match.group(1).lower()))
        for value in _collect(ADO_LABEL_RE, content, 1):
            add(value, "resource")

    for match in IAC_NAME_RE.finditer(content):
        add(
            match.group(1), "domain" if "host" in match.group(0).lower() else "resource"
        )

    lower_path = rel_path.lower()
    if DOTNET_FILE_RE.search(lower_path):
        run(DOTNET_RULES)
    if PYTHON_FILE_RE.search(lower_path):
        run(PYTHON_RULES)
    if K8S_FILE_RE.search(content):
        run(K8S_RULES)
        for value in _collect(K8S_IMAGE_RE, content, 1):
            add_image(value)

    for value in _collect(DOCKER_FROM_RE, content, 1):
        add_image(value)
    for value in _collect(DOCKER_IMAGE_RE, content, 1):
        add_image(value)
    for value in _collect(PUBLIC_DOMAIN_RE, content):
        add(value, "domain")

    return added


# --- replacement -----------------------------------------------------------


class Replacer:
    """Apply a mapping to text, longest value first. Reversible."""

    def __init__(
        self, mapping: Mapping, customer_keys: set[str], reverse: bool = False
    ):
        pairs = list(mapping.real_to_fake.items())
        if reverse:
            pairs = [(fake, real) for real, fake in pairs]
        pairs.sort(key=lambda pair: len(pair[0]), reverse=True)
        self.rules: list[tuple[re.Pattern[str], str]] = []
        for source, target in pairs:
            escaped = re.escape(source)
            is_customer = bool(
                CUSTOMER_FAKE_RE.match(source if reverse else target)
            ) or (not reverse and source in customer_keys)
            if is_customer:
                pattern = re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])")
            elif TOKEN_RE.match(source):
                # A trailing dot ends a sentence unless a token char follows it.
                pattern = re.compile(
                    rf"(?<![{TOKEN_CHARS}]){escaped}(?![A-Za-z0-9_-])(?!\.[A-Za-z0-9_-])"
                )
            else:
                pattern = re.compile(escaped)
            self.rules.append((pattern, target))

    def __call__(self, text: str) -> str:
        for pattern, target in self.rules:
            text = pattern.sub(lambda _m, t=target: t, text)
        return text

    def leftovers(self, text: str) -> list[str]:
        """Return the tokens of every source value still present in ``text``."""
        return [target for pattern, target in self.rules if pattern.search(text)]

    def path(self, rel: Path) -> Path:
        """Apply the mapping to every part of a relative path."""
        parts = [self(part) for part in rel.parts]
        if any(not p or p in {".", ".."} or "/" in p or "\\" in p for p in parts):
            raise SystemExit(f"error: mapping makes {rel} an unsafe path")
        return Path(*parts) if parts else rel


# --- files -----------------------------------------------------------------

Transform = Callable[[str], str]


@dataclass
class Handler:
    """Read a file as text for scanning, and copy it with a text transform.

    ``transform`` returns notes for the report, such as flattened paragraphs.
    """

    kind: str
    extract: Callable[[Path], str]
    transform: Callable[[Path, Path, Transform], list[str]]


def _text_extract(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def _text_transform(src: Path, dst: Path, fn: Transform) -> list[str]:
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(fn(_text_extract(src)).encode("utf-8"))
    return []


def _merge_texts(texts: list[str], fn: Transform) -> tuple[list[str], bool]:
    """Apply ``fn`` to the runs of one paragraph.

    A value split over several formatting runs is not found run by run. Then
    the paragraph text goes into the first run and the formatting of that
    paragraph flattens. Returns the new run texts and whether it flattened.
    """
    full = "".join(texts)
    new_full = fn(full)
    if new_full == full:
        return texts, False
    per_run = [fn(t) for t in texts]
    if "".join(per_run) == new_full:
        return per_run, False
    return [new_full] + [""] * (len(texts) - 1), True


@dataclass
class Para:
    """The runs of one paragraph: their texts and a way to write them back."""

    texts: list[str]
    write: Callable[[list[str]], None]


def _docx_paras(package: Any) -> Iterator[Para]:
    from docx.opc.part import XmlPart
    from docx.oxml.ns import qn
    from docx.text.run import Run

    for part in package.iter_parts():
        if not isinstance(part, XmlPart):
            continue
        for p in part.element.iter(qn("w:p")):
            runs = [
                Run(r, None) for r in p.xpath("./w:r | ./w:hyperlink/w:r | ./w:ins/w:r")
            ]
            if not runs:
                continue

            def write(new: list[str], runs: list[Any] = runs) -> None:
                for run, text in zip(runs, new, strict=True):
                    if run.text != text:
                        run.text = text

            yield Para([r.text for r in runs], write)


def _pptx_paras(package: Any) -> Iterator[Para]:
    from pptx.opc.package import XmlPart
    from pptx.oxml.ns import qn

    for part in package.iter_parts():
        if not isinstance(part, XmlPart):
            continue
        for p in part._element.iter(qn("a:p")):
            nodes = [
                t for r in p.findall(qn("a:r")) if (t := r.find(qn("a:t"))) is not None
            ]
            if not nodes:
                continue

            def write(new: list[str], nodes: list[Any] = nodes) -> None:
                for node, text in zip(nodes, new, strict=True):
                    node.text = text

            yield Para([n.text or "" for n in nodes], write)


CORE_FIELDS = (
    "author",
    "category",
    "comments",
    "keywords",
    "last_modified_by",
    "subject",
    "title",
)


def _external_rels(package: Any) -> Iterator[Any]:
    """Yield external relationships, such as hyperlink targets."""
    holders = list(package.iter_parts())
    if getattr(package, "rels", None) is not None:
        holders.append(package)
    for holder in holders:
        for rel in holder.rels.values():
            if rel.is_external and isinstance(rel._target, str):
                yield rel


NOT_A_PACKAGE = "not an Office package, maybe encrypted by a sensitivity label"


def _open_package(opener: Callable[[str], Any], path: Path) -> Any:
    """Open an Office file, or raise ValueError when the library cannot."""
    try:
        return opener(str(path))
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):
        raise
    except Exception as exc:  # library specific open errors
        raise ValueError(NOT_A_PACKAGE) from exc


def _office_open(path: Path) -> tuple[Any, Any, Callable[[Any], Iterator[Para]]]:
    """Return the document, its package and its paragraph iterator."""
    if path.suffix.lower() == ".docx":
        import docx

        doc = _open_package(docx.Document, path)
        return doc, doc.part.package, _docx_paras
    from pptx import Presentation

    prs = _open_package(Presentation, path)
    return prs, prs.part.package, _pptx_paras


def _office_extract(path: Path) -> str:
    doc, package, paras = _office_open(path)
    lines = ["".join(p.texts) for p in paras(package)]
    lines.extend(rel._target for rel in _external_rels(package))
    for name in CORE_FIELDS:
        value = getattr(doc.core_properties, name, "")
        if value:
            lines.append(value)
    return "\n".join(lines)


def _office_transform(src: Path, dst: Path, fn: Transform) -> list[str]:
    doc, package, paras = _office_open(src)
    flattened = 0
    for para in paras(package):
        new, merged = _merge_texts(para.texts, fn)
        if new != para.texts:
            para.write(new)
        flattened += merged
    for rel in _external_rels(package):
        rel._target = fn(rel._target)
    for name in CORE_FIELDS:
        value = getattr(doc.core_properties, name, "")
        if value and fn(value) != value:
            setattr(doc.core_properties, name, fn(value))
    dst.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(dst))
    return [f"{flattened} paragraphs flattened (value split over runs)"] * bool(
        flattened
    )


XLSX_CORE_FIELDS = (
    "creator",
    "lastModifiedBy",
    "title",
    "subject",
    "description",
    "keywords",
    "category",
)


def _xlsx_strings(wb: Any) -> Iterator[tuple[Any, str]]:
    """Yield (owner, text) for every string cell, comment and link target."""
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str):
                    yield cell, cell.value
                if cell.comment is not None:
                    yield cell.comment, cell.comment.text
                if cell.hyperlink is not None and cell.hyperlink.target:
                    yield cell.hyperlink, cell.hyperlink.target


def _xlsx_extract(path: Path) -> str:
    import openpyxl

    wb = _open_package(openpyxl.load_workbook, path)
    lines = [ws.title for ws in wb.worksheets]
    lines.extend(text for _owner, text in _xlsx_strings(wb))
    lines.extend(
        v
        for name in XLSX_CORE_FIELDS
        if isinstance(v := getattr(wb.properties, name), str)
    )
    return "\n".join(lines)


def _xlsx_transform(src: Path, dst: Path, fn: Transform) -> list[str]:
    import openpyxl

    notes: list[str] = []
    wb = _open_package(openpyxl.load_workbook, src)
    for owner, text in list(_xlsx_strings(wb)):
        new = fn(text)
        if new == text:
            continue
        if hasattr(owner, "target"):
            owner.target = new
        elif hasattr(owner, "text"):
            owner.text = new
        else:
            owner.value = new
    for ws in wb.worksheets:
        ws.title = fn(ws.title)
    for name in XLSX_CORE_FIELDS:
        value = getattr(wb.properties, name)
        if isinstance(value, str):
            setattr(wb.properties, name, fn(value))
    dst.parent.mkdir(parents=True, exist_ok=True)
    wb.save(dst)
    for label, prefix in (("charts", "xl/charts/"), ("images", "xl/media/")):
        before, after = _zip_count(src, prefix), _zip_count(dst, prefix)
        if after < before:
            notes.append(f"{before - after} of {before} {label} lost on save")
        elif before:
            notes.append(f"{before} {label} rewritten by openpyxl, check them")
    return notes


def _zip_count(path: Path, prefix: str) -> int:
    with zipfile.ZipFile(path) as zf:
        return sum(n.startswith(prefix) and not n.endswith("/") for n in zf.namelist())


HANDLERS: dict[str, Handler] = {
    "text": Handler("text", _text_extract, _text_transform),
    "docx": Handler("docx", _office_extract, _office_transform),
    "pptx": Handler("pptx", _office_extract, _office_transform),
    "xlsx": Handler("xlsx", _xlsx_extract, _xlsx_transform),
}
OFFICE_SUFFIXES = {".docx": "docx", ".pptx": "pptx", ".xlsx": "xlsx"}
UNREADABLE = (UnicodeDecodeError, OSError, ValueError, KeyError, zipfile.BadZipFile)


def classify(path: Path) -> tuple[Handler | None, str]:
    """Pick the handler for a file, or give the reason it is skipped."""
    suffix = path.suffix.lower()
    if path.name in TEXT_NAMES or suffix in TEXT_EXTENSIONS:
        return HANDLERS["text"], ""
    if suffix in OFFICE_SUFFIXES:
        return HANDLERS[OFFICE_SUFFIXES[suffix]], ""
    return None, "unsupported type, not copied"


def walk(root: Path) -> Iterator[Path]:
    """Yield file paths relative to ``root``, skipping tool and build folders."""
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        parts = rel.parts
        if any(part in SKIP_DIRS for part in parts[:-1]):
            continue
        if any(part.startswith(".") for part in parts[:-1]):
            continue
        if rel.name.startswith("~$"):
            continue
        if rel.name.startswith(".") and rel.name not in TEXT_NAMES:
            continue
        yield rel


def raw_text(path: Path) -> str:
    """All text a file holds. Office files: every part of the zip as text."""
    if path.suffix.lower() in OFFICE_SUFFIXES:
        with zipfile.ZipFile(path) as zf:
            return "\n".join(
                zf.read(name).decode("utf-8", errors="ignore") for name in zf.namelist()
            )
    return path.read_bytes().decode("utf-8", errors="ignore")


# --- report ----------------------------------------------------------------


@dataclass
class Report:
    command: str
    root: Path
    lines: list[str] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)
    notes: list[tuple[str, str]] = field(default_factory=list)
    findings: list[str] = field(default_factory=list)
    written: int = 0
    next_command: str = ""

    def skip(self, rel: Path, reason: str) -> None:
        self.skipped.append((rel.as_posix(), reason))

    def note(self, rel: Path, notes: list[str]) -> None:
        self.notes.extend((rel.as_posix(), n) for n in notes)

    def render(self) -> str:
        out = [f"pseudo {self.command}  root={self.root}"]
        out.extend(f"  {line}" for line in self.lines)
        if self.command != "show":
            out.append(f"  skipped:   {len(self.skipped)} files")
            out.extend(f"    - {name}: {reason}" for name, reason in self.skipped)
            if self.notes:
                out.append(f"  notes:     {len(self.notes)}")
                out.extend(f"    - {name}: {note}" for name, note in self.notes)
        if self.findings:
            out.append(f"  findings:  {len(self.findings)}")
            out.extend(f"    - {finding}" for finding in self.findings)
        if self.next_command:
            out.append(f"next: {self.next_command}")
        return "\n".join(out)


def _entity_lines(mapping: Mapping, new: int) -> list[str]:
    counts = mapping.by_category()
    total = sum(counts.values())
    detail = ", ".join(f"{category} {count}" for category, count in counts.items())
    return [f"entities:  {total} total, {new} new", f"  {detail or 'none'}"]


def _script() -> str:
    return f"uv run {Path(__file__).resolve()}"


def _prepare_output(path: Path, force: bool) -> None:
    if path.exists() and any(path.iterdir()):
        if not force:
            raise SystemExit(
                f"error: {path} exists and is not empty. Use --force to replace it."
            )
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def _reason(exc: Exception) -> str:
    if isinstance(exc, UnicodeDecodeError):
        return "not UTF-8"
    if isinstance(exc, zipfile.BadZipFile) or str(exc) == NOT_A_PACKAGE:
        return NOT_A_PACKAGE
    return f"unreadable ({type(exc).__name__})"


# --- commands --------------------------------------------------------------


def cmd_apply(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    originals = root / args.originals
    pseudo = root / args.pseudo
    if not originals.is_dir():
        raise SystemExit(f"error: {originals} is not a folder")

    mapping = Mapping.load(root / MAPPING_FILE)
    before = len(mapping.real_to_fake)
    report = Report("apply", root)
    files: list[tuple[Path, Handler]] = []
    texts: dict[Path, str] = {}
    for rel in walk(originals):
        handler, reason = classify(originals / rel)
        if handler is None:
            report.skip(rel, reason)
            continue
        try:
            texts[rel] = handler.extract(originals / rel)
        except UNREADABLE as exc:
            report.skip(rel, _reason(exc))
            continue
        files.append((rel, handler))

    # A new token must not occur in the originals, or restore would change it.
    mapping.corpus = "\n".join(texts.values())
    for rel, text in texts.items():
        scan(text, rel.as_posix(), mapping)
    names = read_names(root / NAMES_FILE)
    customer_keys = seed_names(mapping, names)
    paths = "\n".join(rel.as_posix() for rel in texts)
    seed_variants(mapping, names, mapping.corpus + "\n" + paths)
    new = len(mapping.real_to_fake) - before
    report.lines.append(f"originals: {args.originals} ({len(files)} files)")
    if args.dry_run:
        report.lines.extend(_entity_lines(mapping, new))
        report.lines.append("dry run:   nothing written")
        report.next_command = f"{_script()} apply {root}"
        print(report.render())
        return 0

    _prepare_output(pseudo, args.force)
    mapping.save(root / MAPPING_FILE)
    replacer = Replacer(mapping, customer_keys)
    for rel, handler in files:
        try:
            notes = handler.transform(
                originals / rel, pseudo / replacer.path(rel), replacer
            )
        except UNREADABLE as exc:
            report.skip(rel, _reason(exc))
            continue
        report.note(rel, notes)
        report.written += 1
    report.lines.append(f"written:   {args.pseudo} ({report.written} files)")
    report.lines.extend(_entity_lines(mapping, new))
    report.lines.append(f"mapping:   {root / MAPPING_FILE}")
    report.next_command = f"{_script()} restore {root}"
    print(report.render())
    return 0


def cmd_restore(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    pseudo = root / args.pseudo
    depseudo = root / args.depseudo
    if not pseudo.is_dir():
        raise SystemExit(f"error: {pseudo} is not a folder")
    mapping_path = root / MAPPING_FILE
    if not mapping_path.exists():
        raise SystemExit(f"error: {mapping_path} not found. Run apply first.")

    mapping = Mapping.load(mapping_path)
    replacer = Replacer(mapping, set(), reverse=True)
    report = Report("restore", root)
    _prepare_output(depseudo, args.force)
    for rel in walk(pseudo):
        handler, reason = classify(pseudo / rel)
        if handler is None:
            report.skip(rel, reason)
            continue
        try:
            notes = handler.transform(
                pseudo / rel, depseudo / replacer.path(rel), replacer
            )
        except UNREADABLE as exc:
            report.skip(rel, _reason(exc))
            continue
        report.note(rel, notes)
        report.written += 1
    report.lines.append(f"restored:  {args.depseudo} ({report.written} files)")
    report.lines.append(
        f"mapping:   {mapping_path} ({len(mapping.real_to_fake)} entities)"
    )
    report.next_command = f"{_script()} verify {root}"
    print(report.render())
    return 0


def _first_difference(a: str, b: str) -> int:
    """Line number (1-based) of the first line where a and b differ."""
    for number, (x, y) in enumerate(
        zip(a.splitlines() + [""], b.splitlines() + [""], strict=False), start=1
    ):
        if x != y:
            return number
    return max(len(a.splitlines()), len(b.splitlines()))


def cmd_verify(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    originals = root / args.originals
    pseudo = root / args.pseudo
    depseudo = root / args.depseudo
    for folder in (originals, pseudo, depseudo):
        if not folder.is_dir():
            raise SystemExit(f"error: {folder} is not a folder. Run apply and restore.")
    mapping_path = root / MAPPING_FILE
    if not mapping_path.exists():
        raise SystemExit(f"error: {mapping_path} not found. Run apply first.")

    mapping = Mapping.load(mapping_path)
    customer_keys = {n.real for n in read_names(root / NAMES_FILE)}
    forward = Replacer(mapping, customer_keys)
    backward = Replacer(mapping, set(), reverse=True)
    report = Report("verify", root)
    checked = 0
    images = 0
    for rel in walk(originals):
        handler, _ = classify(originals / rel)
        if handler is None:
            continue
        pseudo_rel = forward.path(rel)
        depseudo_rel = backward.path(pseudo_rel)
        try:
            original = handler.extract(originals / rel)
        except UNREADABLE:
            continue  # apply already reported this file as skipped
        if not (pseudo / pseudo_rel).is_file():
            report.findings.append(f"missing in {args.pseudo}: {pseudo_rel}")
            continue
        if not (depseudo / depseudo_rel).is_file():
            report.findings.append(f"missing in {args.depseudo}: {depseudo_rel}")
            continue
        checked += 1
        try:
            restored = handler.extract(depseudo / depseudo_rel)
            shared = handler.extract(pseudo / pseudo_rel)
            raw = raw_text(pseudo / pseudo_rel)
        except UNREADABLE as exc:
            report.findings.append(f"{rel.as_posix()}: {_reason(exc)}")
            continue
        if depseudo_rel != rel:
            report.findings.append(
                f"round trip: path {rel.as_posix()} came back as {depseudo_rel}"
            )
        if original != restored:
            line = _first_difference(original, restored)
            report.findings.append(
                f"round trip: {rel.as_posix()} differs from original at line {line}"
            )
        left = sorted(set(forward.leftovers(shared) + forward.leftovers(raw)))
        left += [t for t in forward.leftovers(pseudo_rel.as_posix()) if t not in left]
        if left:
            report.findings.append(
                f"leftover: {pseudo_rel.as_posix()} still holds real values "
                f"mapped to {', '.join(left[:5])}"
                + (f" and {len(left) - 5} more" if len(left) > 5 else "")
            )
        if rel.suffix.lower() in OFFICE_SUFFIXES:
            with zipfile.ZipFile(pseudo / pseudo_rel) as zf:
                images += any(n.startswith(IMAGE_DIRS) for n in zf.namelist())
    report.lines.append(f"checked:   {checked} files (round trip and leftover)")
    if images:
        report.lines.append(
            f"images:    {images} Office files hold images, not inspected"
        )
    report.lines.append(f"result:    {'FAIL' if report.findings else 'PASS'}")
    if report.findings:
        report.next_command = (
            "fix the findings, then run apply --force and restore --force"
        )
    print(report.render())
    return 1 if report.findings else 0


IMAGE_DIRS = ("word/media/", "ppt/media/", "xl/media/")


def mask(value: str) -> str:
    """Hide a real value: first character and length only."""
    return value[:1] + "*" * min(len(value) - 1, 12) + f" ({len(value)})"


def cmd_show(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    mapping_path = root / MAPPING_FILE
    if not mapping_path.exists():
        raise SystemExit(f"error: {mapping_path} not found. Run apply first.")
    mapping = Mapping.load(mapping_path)
    report = Report("show", root)
    by_category: dict[str, list[tuple[str, str]]] = {}
    for real, fake in mapping.real_to_fake.items():
        by_category.setdefault(category_of_fake(fake) or "custom", []).append(
            (fake, real if args.real else mask(real))
        )
    report.lines.append(f"entities:  {len(mapping.real_to_fake)} total")
    for category in sorted(by_category):
        rows = sorted(by_category[category])
        report.lines.append(f"{category} ({len(rows)})")
        report.lines.extend(f"  {fake}  <-  {shown}" for fake, shown in rows)
    print(report.render())
    return 0


# --- cli -------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pseudo.py",
        description="Pseudonymize a customer folder and restore it.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p: argparse.ArgumentParser) -> None:
        p.add_argument("root", help="customer root folder")
        p.add_argument(
            "--originals", default=DEFAULT_ORIGINALS, help="input folder name"
        )
        p.add_argument(
            "--pseudo", default=DEFAULT_PSEUDO, help="pseudonymized folder name"
        )
        p.add_argument(
            "--depseudo", default=DEFAULT_DEPSEUDO, help="restored folder name"
        )

    apply_p = sub.add_parser(
        "apply", help="scan originals, extend mapping, write pseudo/"
    )
    common(apply_p)
    apply_p.add_argument("--dry-run", action="store_true", help="scan and report only")
    apply_p.add_argument(
        "--force", action="store_true", help="replace an existing pseudo/"
    )
    apply_p.set_defaults(func=cmd_apply)

    restore_p = sub.add_parser(
        "restore", help="reverse the mapping on pseudo/, write depseudo/"
    )
    common(restore_p)
    restore_p.add_argument(
        "--force", action="store_true", help="replace an existing depseudo/"
    )
    restore_p.set_defaults(func=cmd_restore)

    verify_p = sub.add_parser(
        "verify", help="check the round trip and that no real value is left"
    )
    common(verify_p)
    verify_p.set_defaults(func=cmd_verify)

    show_p = sub.add_parser("show", help="list the mapping by category")
    show_p.add_argument("root", help="customer root folder")
    show_p.add_argument(
        "--real", action="store_true", help="show real values, not masked"
    )
    show_p.set_defaults(func=cmd_show)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
