"""Read-only preflight checks for Azure VMs before a deployment.

Checks what an infrastructure-as-code plan does not: VM size offered in the region,
subscription restrictions, encryption at host, disk controller, image exists,
image generation, Marketplace terms, and vCPU quota. Existing VMs with the same
name only count for growth. Changes nothing in Azure.

Usage:
  python3 azure-vm-preflight.py --location germanywestcentral \\
      --resource-group rg-app-dev --vms vms.json

vms.json:
  [{"name": "vm-app-01", "vmSize": "Standard_D2s_v5",
    "diskControllerType": "SCSI",
    "imageReference": {"publisher": "Canonical", "offer": "ubuntu-24_04-lts",
                       "sku": "server", "version": "24.04.202611170"}}]

Requires the Azure CLI, logged in. Exit code 1 when a check fails.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

DESCRIPTION = "Read-only preflight checks for Azure VMs before a deployment."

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
    """A check the identity may not run; reported, not a failure."""
    print(f"SKIP  {message}")


def denied(error: subprocess.CalledProcessError) -> bool:
    return "AuthorizationFailed" in (error.stderr or "")


def vcpus(sku: dict[str, Any]) -> int:
    return next(
        (int(c["value"]) for c in sku.get("capabilities", []) if c["name"] == "vCPUs"),
        0,
    )


def check_image(urn: str, location: str, size: str, caps: dict[str, str]) -> None:
    try:
        found = az("vm", "image", "show", "--location", location, "--urn", urn)
    except subprocess.CalledProcessError as error:
        if denied(error):
            skip(f"image {urn}: no read permission for this identity")
            return
        report(False, f"image {urn} exists in {location}")
        return
    report(True, f"image {urn} exists in {location}")
    generation = found.get("hyperVGeneration")
    report(
        generation in caps.get("HyperVGenerations", "").split(","),
        f"{size} supports image generation {generation}",
    )
    if not found.get("plan"):
        return
    try:
        terms = az("vm", "image", "terms", "show", "--urn", urn)
    except subprocess.CalledProcessError as error:
        if denied(error):
            skip(f"Marketplace terms for {urn}: no read permission for this identity")
            return
        raise
    report(bool(terms.get("accepted")), f"Marketplace terms accepted for {urn}")


def check_vms(vms: list[dict[str, Any]], location: str, resource_group: str) -> None:
    skus = {
        sku["name"]: sku
        for sku in az(
            "vm",
            "list-skus",
            "--location",
            location,
            "--resource-type",
            "virtualMachines",
        )
    }
    usage = {
        u["name"]["value"].lower(): u
        for u in az("vm", "list-usage", "--location", location)
    }
    try:
        current = az("vm", "list", "--resource-group", resource_group)
    except subprocess.CalledProcessError:
        current = []  # resource group not there yet: every VM is new
    existing = {vm["name"].lower(): vm["hardwareProfile"]["vmSize"] for vm in current}

    needed: Counter[str] = Counter()
    checked: set[tuple[str, str, str]] = set()
    for vm in vms:
        size, image = vm["vmSize"], vm["imageReference"]
        controller = vm.get("diskControllerType", "SCSI")
        sku = skus.get(size)
        urn = ":".join(image[k] for k in ("publisher", "offer", "sku", "version"))
        if (size, urn, controller) not in checked:
            checked.add((size, urn, controller))
            report(sku is not None, f"{size} is offered in {location}")
            if sku is None:
                continue
            caps = {c["name"]: c["value"] for c in sku.get("capabilities", [])}
            report(
                not sku.get("restrictions"), f"{size} has no subscription restrictions"
            )
            report(
                caps.get("EncryptionAtHostSupported") == "True",
                f"{size} supports encryption at host",
            )
            report(
                controller in caps.get("DiskControllerTypes", "SCSI").split(","),
                f"{size} supports disk controller {controller}",
            )
            check_image(urn, location, size, caps)
        if sku is None:
            continue
        needed[sku["family"]] += vcpus(sku)
        needed["cores"] += vcpus(sku)
        old = skus.get(existing.get(vm["name"].lower(), ""))
        if old:
            needed[old["family"]] -= vcpus(old)
            needed["cores"] -= vcpus(old)

    for family, count in needed.items():
        count = max(count, 0)
        entry = usage.get(family.lower())
        free = int(entry["limit"]) - int(entry["currentValue"]) if entry else 0
        report(
            entry is not None and free >= count,
            f"quota {family}: need {count} vCPUs, free {free}",
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument("--location", required=True)
    parser.add_argument("--resource-group", required=True)
    parser.add_argument("--vms", required=True, type=Path, help="JSON list of VMs")
    args = parser.parse_args()

    vms = json.loads(args.vms.read_text())
    account = az("account", "show")
    print(f"Subscription {account['name']} ({account['id']}), {args.location}")
    check_vms(vms, args.location, args.resource_group)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
