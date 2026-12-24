# Reviewing Terraform imports by address and cloud ID

[Network recovery](01-brownfield-adoption.md) · [State and drift](02-state-and-drift.md) · **Plan review**

**Decision under review.** May this dev plan bind exactly three existing Alibaba Cloud vSwitches to the intended Terraform addresses without changing cloud resources?

The Python reviewer passed the saved import plan. A human executed the change. A separate verification plan exposed a limitation in the reviewer even after all 26 tests passed.

## Why checking actions alone fails

The saved plan listed seven managed objects. All seven showed `["no-op"]`. Only three had an import ID. Filtering for `["import"]` would have missed every planned import.

| Instance key | Actions | Import ID (redacted) |
|---|---|---|
| `vpc_1-subnet_1` | no-op | None |
| `vpc_1-subnet_2` | no-op | A |
| `vpc_1-subnet_3` | no-op | B |
| `vpc_2-subnet_1` | no-op | None |
| `vpc_2-subnet_2` | no-op | C |

The two existing VPCs also had no import ID. For this plan, `change.actions` described the cloud resource action and `change.importing.id` identified an object to bind.

## Review a saved plan

Run from the repository root with the dev module initialized, Python dependencies installed and an existing saved plan available. This example inspects the original adoption plan. **Do not reapply it.** A fresh plan after adoption should contain zero imports.

```bash
terraform -chdir=terraform/environments/dev show -json bulk-import-vswitch.tfplan |
  jq '[.resource_changes[] | {
    address,
    actions: .change.actions,
    import_id: .change.importing.id
  }]'

python scripts/review_plan.py \
  --plan terraform/environments/dev/bulk-import-vswitch.tfplan \
  --allowed terraform/allowed/dev-vswitch-import.json
```

The allowed file moved under `terraform/allowed/` after the original run. Supply the path explicitly. The console label `Approved imports` in the recorded run counts allowed entries. It does not prove independent human approval.

### Expected input shape

The following example uses synthetic IDs. The keys are complete Terraform resource addresses.

```json
{
  "alicloud_vswitch.subnet[\"vpc_1-subnet_2\"]": "vsw-example-a",
  "alicloud_vswitch.subnet[\"vpc_1-subnet_3\"]": "vsw-example-b",
  "alicloud_vswitch.subnet[\"vpc_2-subnet_2\"]": "vsw-example-c"
}
```

The lab used a one-change exact match. If A and B trade places, counts and ID sets still agree. Dictionary equality detects the swapped bindings. Reject repeated addresses before assignment to prevent silent overwrites, and track repeated IDs separately within this vSwitch scope.

### Rules exercised in the lab

1. Require a complete, error-free, applyable import plan.
2. Reject resource actions other than `["no-op"]` for this narrowly scoped change.
3. Read `resource["change"].get("importing")`. Skip entries without import metadata.
4. Reject duplicate import addresses and IDs. Compare the actual dictionary with the allowed dictionary.
5. Report the result and leave execution to the human operator.

[Review code](../../scripts/review_plan.py) · [Review tests](../../scripts/tests/test_review_plan.py) · [Discovery tests](../../scripts/tests/test_discover_resources.py)

## Test evidence

Run `python -m pytest scripts/tests/ -v` in the activated virtual environment.

| Suite | Passed | Examples |
|---|---:|---|
| Discovery | 14 | Invalid environment, missing directory, pagination, empty first page, duplicate IDs, candidate selection and conflicting keys |
| Plan review | 12 | Valid mapping, duplicate IDs or addresses, swapped bindings, seven rejected action cases and an incomplete plan |
| Total | 26 | Local pytest run |

The first integration run failed before validation because the scope file was missing. Once the file was available, the reviewer matched all three imports. The unit tests supplied in-memory dictionaries and never opened that file.

## Known defect · A successful verification plan can fail review

| Signal | Saved adoption plan | Fresh verification plan |
|---|---|---|
| Plan exit code | 2 | 0 |
| `complete` | true | true |
| `errored` | false | false |
| `applyable` | true | false |
| Import count | 3 | 0 |
| Unique resource actions | no-op | no-op |

The original reviewer requires `applyable == true`. That rule rejects the valid verification plan. Reusing the previous three-entry scope would also fail exact matching. Reading the original saved plan after apply still returns three imports because it describes the earlier decision.

### Proposed behavior for the next revision

| Input | Expected decision |
|---|---|
| Complete plan, no changes, no scope supplied | `NO_CHANGES` and skip apply |
| Nonempty import set, no scope supplied | `FAILED` |
| Explicit file missing, malformed or containing duplicate JSON keys | `FAILED` |
| Allowed mappings match exactly, pure import, applyable | `REVIEW_PASSED` and wait for human approval |
| Unexpected operation, incomplete plan or unknown format | `FAILED` |

These are regression targets. The 26 passing tests do not establish this behavior. Before returning `NO_CHANGES`, verify the exit code from the same plan run and inspect output changes, moves, deferred operations and action invocations. Never infer success from `applyable: false` alone.

## Trust boundaries and remaining work

- **Scope.** The current inventory reads the dev root module. Extend traversal to child modules and check other stacks before classifying an object as unowned.
- **Independent review.** AI helped draft code and tests. A second agent can flag concerns. An independent reviewer should control the allowed mappings and trusted policy code. A local JSON file alone provides no separation of duties.
- **Execution.** Bind approval to the exact plan artifact and commit. Use a separately authorized execution identity. The lab printed a human approval reminder without enforcing a CI deployment gate.
- **Publication.** Exclude state, saved plans and generated inventory from version control. Git history credential scanning remains pending. A filename check alone cannot establish that historical commits contain no secrets.
