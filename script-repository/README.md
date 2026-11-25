# Script repository

Reusable scripts, independent of tooling (Bicep, Terraform) and customer.

| Script | Purpose |
| --- | --- |
| `azure-vm-preflight.py` | Read-only checks before deploying Azure VMs |
| `azure-register-providers.py` | Register providers a Terraform plan needs |
| `azure-quota-regions.py` | Read-only VM size and vCPU quota check per region |

`azure-vm-preflight.py` checks VM size, subscription restrictions, encryption at
host, disk controller, image, image generation, Marketplace terms and vCPU
quota.

`azure-register-providers.py` reads `terraform show -json` output, maps azurerm
types via the provider docs and azapi types via their `type`, then registers
the missing providers. Use `--dry-run` to only list them.

`azure-quota-regions.py` checks per region if each VM size is offered without
restrictions and if enough vCPUs are free per family and in total.

Run `python3 <script> --help` for usage.
