# What changed in state when the cloud tag changed?

[Network recovery](01-brownfield-adoption.md) · **State and drift** · [Plan review](03-automated-plan-review.md)

I changed the `Owner` tag of `alicloud_vpc.vpc_2` in the Alibaba Cloud console. Terraform still reported `tf-lab` in saved state while the cloud API returned `network-team`. The experiment tracked when Terraform observed that difference, when it persisted the new value and what it would do next.

## Three views of one resource

| View | Question | Evidence |
|---|---|---|
| Configuration | What value did the team declare? | `Owner = var.owner`, resolving to `tf-lab` |
| Persistent state | What value did Terraform last save for this address? | `terraform show -json` without a plan file |
| Cloud | What did the provider or API observe at query time? | `DescribeVpcs` filtered by the real VPC ID |

The console edit happened before I recorded the first checksum. The first measurement therefore establishes a **post-edit, pre-refresh baseline**. The earlier successful plan and the saved tag establish the prior expectation. I have no pre-edit file checksum.

## Experiment 1 · Compare two plans

From `terraform/environments/dev`, I compared a normal plan and a refresh-only plan against the same saved state. These commands reproduce the comparison if the same drift exists. They do not recreate the console edit.

```bash
terraform plan -input=false -detailed-exitcode -out=drift.tfplan
echo $?
terraform plan -refresh-only -input=false -detailed-exitcode -out=refresh-only.tfplan
echo $?
```

Both commands returned 2. The plans answered different questions.

| Field for `vpc_2` | Normal plan | Refresh-only plan |
|---|---|---|
| `resource_drift` | `tf-lab → network-team` | `tf-lab → network-team` |
| `resource_changes` | `network-team → tf-lab` | No resource action |
| Persistent owner after planning | `tf-lab` | `tf-lab` |
| Saved state serial after planning | 3 | 3 |

**Read the arrows in order.** The first compares the previous record with the cloud observation. The second compares that observation with the proposed outcome. A normal plan can contain both. The refresh-only JSON omitted `resource_changes` in this run. The query below returns an empty array for that missing field.

```bash
for file in drift.tfplan refresh-only.tfplan
do
  echo "$file"
  terraform show -json "$file" | jq '
    def owner_changes:
      [.[]? | select(.address == "alicloud_vpc.vpc_2")
       | {actions: .change.actions,
          before: .change.before.tags.Owner,
          after: .change.after.tags.Owner}] ;
    {observed: (.resource_drift | owner_changes),
     proposed: (.resource_changes | owner_changes)}'
done
```

The local file checksum stayed unchanged across both plans. Terraform read the remote object during planning and used the refreshed value in the plan. The saved state still held the old value.

## Experiment 2 · Persist the observation

I reviewed and applied the refresh-only plan in dev. The apply summary reported zero resources added, changed or destroyed. The local state checksum changed and the serial advanced. A subsequent normal plan still proposed one in-place update.

| Checkpoint | Desired owner | Saved owner | Cloud owner | Serial |
|---|---|---|---|---:|
| After the first console edit | tf-lab | tf-lab | network-team | 3 |
| After both plans | tf-lab | tf-lab | network-team | 3 |
| After refresh-only apply | tf-lab | network-team | network-team | 4 |
| After manual restoration and a new refresh-only apply | tf-lab | tf-lab | tf-lab | 5 |

The lineage remained unchanged. Serial 7 was observed later, after vSwitch adoption. Serial tracks state revisions and cannot identify who changed a tag.

### Inspect the current record

```bash
terraform state pull | jq '{serial, lineage}'
terraform show -json | jq '
  .values.root_module.resources[]
  | select(.address == "alicloud_vpc.vpc_2")
  | {address, owner: .values.tags.Owner}'
sha256sum terraform.tfstate
```

The checksum command assumes the local backend and default workspace used here. Keep raw state and plan JSON private. The commands above print selected fields only.

### Decide who can resolve drift

The lab deliberately preserved the read-only cloud role. I restored the original tag through the console with an authorized identity, generated a **new** refresh-only plan, reviewed it and applied it. The next normal plan returned 0.

| Situation | Decision |
|---|---|
| Approved console change | Update the declared intent through review and verify the next normal plan. |
| Unapproved console change | Investigate the actor and impact, then restore the approved value through an authorized change. |
| Ownership disputed | Preserve both observations and ask the accountable owners to resolve the discrepancy. |

A refresh-only apply can record an observation. It cannot decide ownership or rewrite the HCL. Allowing a discovery agent to edit ownership tags could erase the very conflict it should report.

## Experiment 3 · Can an explicit ID replace import?

In a separate directory with empty local state, I used the same existing vSwitch, provider and network settings. I ran plans only. The independent directory never took ownership of the object.

| Case | Only relevant difference | Observed result | Exit |
|---|---|---|---:|
| A | Matching resource arguments | One create, ID unknown until apply | 2 |
| B | Added `id` inside the resource | Validation and planning failed with `Invalid or unknown key` | 1 |
| C | Removed that argument and supplied an import block | One import, zero creates, updates or destroys | 2 |

An AI-assisted prediction favored a create in case B. The installed schema exposed `id` as both optional and computed, but validation rejected the assignment. The experiment established behavior for this provider and resource. It did not establish the internal cause.

**Operational lesson.** Cases A and C and the drift plans all returned 2. Use the exit code to detect a difference, then inspect the plan to classify it. A scheduled job that labels every 2 as drift will misclassify planned imports and configuration changes.
