"""Compare Azure regions for a list of VMs: size offered and vCPU quota free.

Per region: is each VM size offered without subscription restrictions, and are
enough vCPUs free per VM family and in total. Ends with the regions where the
whole list fits. Changes nothing in Azure.

Usage:
  python3 azure-quota-regions.py --vms vms.json \\
      --regions germanywestcentral,westeurope,swedencentral

vms.json: the same format as azure-vm-preflight.py. Only vmSize is used here.
  [{"name": "vm-app-01", "vmSize": "Standard_D2s_v5",
    "diskControllerType": "SCSI",
    "imageReference": {"publisher": "Canonical", "offer": "ubuntu-24_04-lts",
                       "sku": "server", "version": "24.04.202611170"}}]

Requires the Azure CLI, logged in. Exit code 1 when the list fits in no region.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

DESCRIPTION = "Compare Azure regions for VM sizes and free vCPU quota."
DEFAULT_REGIONS = "germanywestcentral,westeurope,swedencentral"


def az(*args: str) -> Any:
    """Run an az command (no shell) and return parsed JSON output."""
    result = subprocess.run(
        ["az", *args, "--output", "json", "--only-show-errors"],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout or "null")


def vcpus(sku: dict[str, Any]) -> int:
    return next(
        (int(c["value"]) for c in sku.get("capabilities", []) if c["name"] == "vCPUs"),
        0,
    )


def line(ok: bool, item: str, detail: str) -> bool:
    print(f"  {'PASS' if ok else 'FAIL'}  {item:<32} {detail}")
    return ok


def check_region(sizes: Counter[str], region: str) -> bool:
    """Print the table for one region; True when every VM fits."""
    print(f"{region}")
    try:
        skus = {
            sku["name"]: sku
            for sku in az(
                "vm",
                "list-skus",
                "--location",
                region,
                "--resource-type",
                "virtualMachines",
            )
        }
        usage = {
            u["name"]["value"].lower(): u
            for u in az("vm", "list-usage", "--location", region)
        }
    except subprocess.CalledProcessError as error:
        return line(False, "region", (error.stderr or "az failed").strip()[:80])

    fits = True
    needed: Counter[str] = Counter()
    for size, count in sorted(sizes.items()):
        sku = skus.get(size)
        if sku is None:
            fits = line(False, size, "not offered") and fits
            continue
        restrictions = sku.get("restrictions") or []
        reasons = ", ".join(
            f"{r.get('type')}: {r.get('reasonCode')}" for r in restrictions
        )
        fits = line(not restrictions, size, reasons or "offered") and fits
        needed[sku["family"]] += vcpus(sku) * count
        needed["cores"] += vcpus(sku) * count

    for family, count in sorted(needed.items(), key=lambda f: f[0] == "cores"):
        entry = usage.get(family.lower())
        free = int(entry["limit"]) - int(entry["currentValue"]) if entry else 0
        name = "total regional vCPUs" if family == "cores" else family
        fits = (
            line(entry is not None and free >= count, name, f"need {count} free {free}")
            and fits
        )
    return fits


def main() -> None:
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument("--vms", required=True, type=Path, help="JSON list of VMs")
    parser.add_argument(
        "--regions", default=DEFAULT_REGIONS, help="comma separated region names"
    )
    args = parser.parse_args()

    sizes = Counter(vm["vmSize"] for vm in json.loads(args.vms.read_text()))
    regions = [r.strip() for r in args.regions.split(",") if r.strip()]
    account = az("account", "show")
    print(f"Subscription {account['name']} ({account['id']})")
    fitting = [region for region in regions if check_region(sizes, region)]
    print(f"fits in: {', '.join(fitting) or 'none'}")
    sys.exit(0 if fitting else 1)


if __name__ == "__main__":
    main()
