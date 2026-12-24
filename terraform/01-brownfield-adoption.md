# Recovering Terraform management of an existing Alibaba Cloud network

**CatsAndDogs · Dev environment · Shanghai · December 2026**

Deleting a VMware VM took the only known copy of my local Terraform state with it. The network survived. Git contained an older configuration, and I had also created resources through the console. Reapplying the old code could have attempted duplicate creates. I rebuilt the bindings for **two VPCs and five vSwitches** from the live inventory.

The final batch imported three vSwitches with zero planned creates, updates or destroys. A fresh plan returned exit code 0. This recovered management of the selected network resources. The original state history and unrelated RAM resources remained outside the recovery scope.

## Scope and evidence

I used WSL, Terraform 1.17.3, the Alibaba Cloud provider 2.7.0, Alibaba Cloud CLI 3.5.3 and Python 3.12.3. The provider used the `terraform-dev` OAuth profile. A caller identity data source confirmed the RAM user. The CLI could list VPCs and received `NoPermission` for RAM user enumeration. Those checks establish two observed permissions, not a full audit of effective access.

| Dev network | Primary CIDR | Observed zone for its vSwitches | vSwitch CIDRs |
|---|---|---|---|
| `vpc_1` | `172.16.0.0/12` | `cn-shanghai-g` | `172.16.1.0/24`, `172.16.2.0/24`, `172.16.3.0/24` |
| `vpc_2` | `10.0.0.0/8` | `cn-shanghai-a` | `10.1.1.0/24`, `10.1.2.0/24` |

Both VPCs were in `cn-shanghai`. Each VPC's observed vSwitches occupied one zone. The inventory provides no evidence of multi-zone failover within either VPC.

## How the recovery worked

```mermaid
flowchart TD
    A[Alibaba Cloud inventory] --> C[Compare vSwitch IDs]
    B[Dev state bindings] --> C
    C --> D[Resolve parent VPC and check keys]
    D --> E[Review generated HCL fragment]
    E --> F[Merge into local.vswitches]
    F --> G[Resource and import blocks]
    G --> H[Review saved plan and allowed mappings]
    H --> I[Human decision and manual apply]
    I --> J[Fresh plan and inventory comparison]
```

### 1. Establish resource identity

I imported the VPCs first so that the vSwitch configuration could reference existing VPC resources. This was a design choice for this stack. A vSwitch can also reference a VPC ID supplied by another stack.

A data source had already listed both VPCs while the managed resource count was still zero. That observation separated inventory visibility from ownership. The [state experiment](02-state-and-drift.md) shows how I verified the distinction.

### 2. Pilot one vSwitch per VPC

Both networks contained a `subnet_1`. I matched inventory to state by cloud ID and used a VPC-qualified key for each Terraform instance. The first plan proposed removing `Environment` and `Owner` from both vSwitches. The local map contained tag data, but the resource block did not pass the tags to the provider. I stopped, connected `local.common_tags` to the resource and regenerated the plan.

```text
Before correction   2 to import, 0 to add, 2 to change, 0 to destroy
After correction    2 to import, 0 to add, 0 to change, 0 to destroy
```

### 3. Generate the remaining entries

[Discovery](../../scripts/discover_resources.py) read three pages of 2, 2 and 1 records. It checked for duplicate IDs before building the dictionary. Indexing first could silently overwrite a repeated ID.

```python
cloud_map = {v["VSwitchId"]: v for v in cloud_vswitches}
managed_ids = {v["vswitch_id"] for v in managed_vswitches}
candidate_ids = cloud_map.keys() - managed_ids
```

A candidate is absent from the inspected dev state. Another team may still manage it. I checked the parent VPC, tags and IDs against the known lab inventory. In a shared account, unresolved ownership should stop the import.

The renderer wrote review fragments under `artifacts/terraform/dev/`. I merged the three reviewed entries into the existing map, keeping the two pilot entries. A later discovery run should return zero candidates. Overwriting the permanent map with that empty result could plan destruction of managed instances.

### 4. Bind addresses to cloud IDs

The two blocks below share the same keys. The resource describes the desired attributes. The import block supplies the existing object's identity. The example uses a synthetic ID and omits the other four map entries.

```hcl
# Excerpt from the local.vswitches map
"vpc_1-subnet_2" = {
  vswitch_name = "subnet_2"
  vswitch_id   = "vsw-example"
  cidr_block   = "172.16.2.0/24"
  zone_id      = "cn-shanghai-g"
  vpc_id       = alicloud_vpc.vpc_1.id
}
```

```hcl
resource "alicloud_vswitch" "subnet" {
  for_each     = local.vswitches
  vswitch_name = each.value.vswitch_name
  cidr_block   = each.value.cidr_block
  zone_id      = each.value.zone_id
  vpc_id       = each.value.vpc_id
  tags         = local.common_tags
}

import {
  for_each = local.vswitches
  to       = alicloud_vswitch.subnet[each.key]
  id       = each.value.vswitch_id
}
```

The VPC reference must render without quotes. The key becomes part of the state address. Once adopted, keep it stable across display-name changes or explicitly migrate the address.

## Acceptance checks

| Metric | After pilot | After final batch |
|---|---:|---:|
| Cloud vSwitches in scope | 5 | 5 |
| Managed vSwitches | 2 | 5 |
| vSwitch coverage | 40% | 100% |
| Import candidates | 3 | 0 |

The [plan review](03-automated-plan-review.md) checked the three exact address-to-ID pairs. After manual import, I ran these checks from the repository root with the dev module initialized and the Python environment active.

```bash
terraform -chdir=terraform/environments/dev state list
terraform -chdir=terraform/environments/dev plan -input=false -detailed-exitcode
echo $?
python scripts/discover_resources.py
```

State listed seven managed objects and two data sources. The fresh plan showed no changes. Discovery returned five unique vSwitches and zero candidates. The coverage denominator is the five vSwitches in this inventory, not all resources in the account.

**Remaining risk.** State was still local. The next recovery exercise will test a remote backend, locking and restoration from an independent machine. The legacy RAM configuration requires a separate review.
