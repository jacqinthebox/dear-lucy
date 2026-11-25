"""Register the Azure resource providers a Terraform plan needs.

The azurerm provider v5 no longer registers resource providers by default, so a
subscription must have them registered before apply. This script reads a plan in
JSON, finds the resource provider namespaces, compares them with the subscription
and registers the missing ones.

- azapi resources: namespace from the `type` attribute (before the first "/").
- azurerm resources: namespaces from the "API Providers" section of the resource
  page in the provider docs on GitHub. Only the resource type name is sent.

Usage:
  terraform show -json tfplan > plan.json
  python3 azure-register-providers.py --plan plan.json --dry-run
  python3 azure-register-providers.py --plan plan.json

Requires the Azure CLI, logged in. Exit code 1 when a check fails.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

DESCRIPTION = "Register the Azure resource providers a Terraform plan needs."
DOCS_URL = (
    "https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm"
    "/main/website/docs/r/{name}.html.markdown"
)
NAMESPACE_LINE = re.compile(r"^\* `([A-Za-z0-9]+(?:\.[A-Za-z0-9]+)+)`")

failures: list[str] = []


def az(*args: str) -> Any:
    """Run an az command (no shell) and return parsed JSON output."""
    result = subprocess.run(
        ["az", *args, "--output", "json", "--only-show-errors"],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout or "null")


def report(ok: bool, message: str) -> None:
    print(f"{'PASS' if ok else 'FAIL'}  {message}")
    if not ok:
        failures.append(message)


def skip(message: str) -> None:
    """A type the script cannot map; reported, not a failure."""
    print(f"SKIP  {message}")


def module_resources(module: dict[str, Any]) -> list[dict[str, Any]]:
    """Resources of a planned_values module and all its child modules."""
    found = list(module.get("resources", []))
    for child in module.get("child_modules", []):
        found += module_resources(child)
    return found


def plan_resources(plan: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """(type, values) of managed resources that are not only being deleted."""
    found = [
        (r["type"], r.get("values") or {})
        for r in module_resources(plan.get("planned_values", {}).get("root_module", {}))
        if r.get("mode") == "managed"
    ]
    for change in plan.get("resource_changes", []):
        if change.get("mode") != "managed":
            continue
        if change.get("change", {}).get("actions") == ["delete"]:
            continue
        found.append((change["type"], change.get("change", {}).get("after") or {}))
    return found


def azurerm_namespaces(resource_type: str) -> tuple[set[str], str]:
    """Namespaces from the azurerm docs page; an empty set comes with a reason."""
    url = DOCS_URL.format(name=resource_type.removeprefix("azurerm_"))
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            page = response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        return set(), f"docs page not found (HTTP {error.code})"
    except urllib.error.URLError as error:
        return set(), f"docs page not reachable ({error.reason})"
    if "## API Providers" not in page:
        return set(), "docs page has no API Providers section"
    section = page.split("## API Providers", 1)[1].split("\n## ", 1)[0]
    namespaces = {
        match.group(1)
        for line in section.splitlines()
        if (match := NAMESPACE_LINE.match(line.strip()))
    }
    return namespaces, "" if namespaces else "API Providers section lists none"


def needed_namespaces(plan: dict[str, Any]) -> dict[str, set[str]]:
    """Namespace -> resource types that need it. Unmapped types are SKIPs."""
    needed: dict[str, set[str]] = {}
    azurerm_types: set[str] = set()
    for resource_type, values in plan_resources(plan):
        if resource_type.startswith("azapi_"):
            api_type = values.get("type")
            if not isinstance(api_type, str) or "/" not in api_type:
                skip(f"{resource_type}: no resolvable type attribute in the plan")
                continue
            namespace = api_type.split("/", 1)[0]
            needed.setdefault(namespace, set()).add(api_type.split("@", 1)[0])
        elif resource_type.startswith("azurerm_"):
            azurerm_types.add(resource_type)
    for resource_type in sorted(azurerm_types):
        namespaces, reason = azurerm_namespaces(resource_type)
        if not namespaces:
            skip(f"{resource_type}: {reason}")
        for namespace in namespaces:
            needed.setdefault(namespace, set()).add(resource_type)
    return needed


def register(needed: dict[str, set[str]], dry_run: bool) -> None:
    state = {
        p["namespace"].lower(): (p["namespace"], p.get("registrationState", ""))
        for p in az(
            "provider",
            "list",
            "--query",
            "[].{namespace:namespace, registrationState:registrationState}",
        )
    }
    already, now = [], []
    for namespace in sorted(needed, key=str.lower):
        users = ", ".join(sorted(needed[namespace]))
        known = state.get(namespace.lower())
        if known is None:
            report(False, f"{namespace}: unknown namespace in this subscription")
            continue
        name, current = known
        if current == "Registered":
            already.append(name)
            report(True, f"{name}: already registered ({users})")
        elif dry_run:
            now.append(name)
            print(f"TODO  {name}: {current}, would register ({users})")
        else:
            try:
                az("provider", "register", "--namespace", name)
            except subprocess.CalledProcessError as error:
                report(False, f"{name}: register failed: {error.stderr.strip()}")
                continue
            now.append(name)
            report(True, f"{name}: was {current}, registration requested ({users})")
    print(f"Already registered: {', '.join(already) or 'none'}")
    label = "To register (dry run)" if dry_run else "Registered now"
    print(f"{label}: {', '.join(now) or 'none'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument(
        "--plan", required=True, type=Path, help="output of terraform show -json"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="only list, do not register"
    )
    args = parser.parse_args()

    plan = json.loads(args.plan.read_text())
    account = az("account", "show")
    print(f"Subscription {account['name']} ({account['id']})")
    register(needed_namespaces(plan), args.dry_run)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
