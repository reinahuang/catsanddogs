# Moving seven Terraform bindings from local state to OSS

[Project overview](../../README.md) · [Authentication and locking](04-backend-auth-and-locking.md) · [Original recovery](01-brownfield-adoption.md)

**Result** — The bindings for both VPCs and all five vSwitches matched the pre-migration backup. A fresh dev plan returned `No changes` with exit code 0. The migration required no infrastructure apply. The destination had a new lineage and serial, so I treated it as a new baseline.

## What moved?

| Item | Before | After |
|---|---|---|
| Dev state | Local root module file | OSS object `dev/terraform.tfstate` |
| Workspace | default | default |
| Lock coordination | Local | TableStore, table `terraform_locks` |
| Managed resources | 7 | 7 |
| State lineage, abbreviated | `4217e577…` | `5d91ee6e…` |
| Serial | 7 | 1 |
| Fresh plan exit code | 0 | 0 |

Bootstrap still uses local state. The test object under `dev/backend-probe/` is independent. The bucket uses standard storage with LRS, private access, public access blocking, AES256 server-side encryption and versioning. Lifecycle rules target noncurrent versions under dev, bootstrap and prod for 30, 180 and 365 days respectively. A retention rule alone does not mean an environment has been migrated or restored.

## One-time cutover record

**Do not repeat this migration on a fresh clone.** The source was a working local state. I paused concurrent operations and checked the default workspace, seven managed instances and a clean plan. Two data sources also appeared in the state list.

1. I copied the local state to a restricted directory outside Git. Both files had identical SHA256 checksums. The backup was still on the same machine.
2. I confirmed the destination key was unused. Only the probe object was present under the dev prefix.
3. I configured the dual-identity wrapper, provider and OSS backend. Terraform requested backend initialization when I attempted a plan.
4. From the repository root I ran the following command once.

```bash
./scripts/tf-wrapper.sh dev init -migrate-state -lock-timeout=30s
```

I confirmed the prompt identified a local source and an empty OSS destination, then answered `yes`. If the destination already contains state, stop and establish ownership before copying anything. Avoid force-copy. Do not apply plans saved before the cutover.

## How I checked the result

The OSS object was 15,707 bytes. Its size alone could not prove the bindings were correct. I compared the module, resource type, logical name, instance key and cloud ID for every managed instance. The sorted comparison returned 0. This catches swapped IDs even when the object count is unchanged.

The following repeatable check expects Bash, jq, the project wrapper and the original backup path in `BACKUP_FILE`. Run it from the repository root immediately after migration. Future intentional resource changes will produce a different baseline.

```bash
(
  set -euo pipefail
  : "${BACKUP_FILE:?Set BACKUP_FILE to the local pre-migration backup}"
  bindings() {
    jq -ceS '
      [.resources[] | select(.mode == "managed") as $r
       | $r.instances[] | [$r.module, $r.type, $r.name, .index_key, .attributes.id]]
      | sort
      | select(length == 7 and all(.[]; .[4] != null))
    '
  }
  before=$(bindings < "$BACKUP_FILE")
  after=$(./scripts/tf-wrapper.sh dev state pull | bindings)
  [[ "$before" == "$after" ]] || { echo "Binding mismatch" >&2; exit 1; }
  echo "Seven bindings match"
  ./scripts/tf-wrapper.sh dev plan -input=false -lock-timeout=30s -detailed-exitcode
)
```

The plan also refreshed all seven resources. Exit code 0 means there were no proposed changes in this scope. Exit code 2 requires review, including output-only differences. Exit code 1 indicates an error.

**An unexpected finding.** I initially expected the lineage to stay the same. I observed a different value on repeated reads. I did not establish the internal cause. Serial numbers from different lineages cannot be used to rank snapshots. I retained the original backup and did not force-push it over the verified remote state.

## What stayed on disk?

| Path relative to the dev module | Observed size | Interpretation |
|---|---:|---|
| `terraform.tfstate` | 0 B | Empty former local file |
| `terraform.tfstate.backup` | 15,707 B | Local backup to protect |
| `.terraform/terraform.tfstate` | 894 B | Backend working-directory metadata |

Running plain `terraform state list` at the repository root reported no state. The wrapper selects the dev module and supplies credentials. Keep the provider lock file `.terraform.lock.hcl` in Git. Exclude local metadata, backups, plans and credentials.

## Reconnecting from a new workstation

Proposed procedure, pending a clean-machine drill. Install Terraform, Bash, jq and Alibaba Cloud CLI. Clone the repository, restore required non-versioned inputs securely, configure the two OAuth profiles and verify endpoint connectivity. Run these commands from the repository root.

```bash
./scripts/tf-wrapper.sh dev init
./scripts/tf-wrapper.sh dev state list
./scripts/tf-wrapper.sh dev plan -input=false -lock-timeout=30s -detailed-exitcode
```

If the list is empty or the plan proposes duplicate creates, stop. Check the working directory, bucket, key, workspace and identity before taking any write action. A restore from an older object version and off-machine protection for bootstrap remain open.

[Terraform backend initialization](https://developer.hashicorp.com/terraform/cli/commands/init) · [Backend configuration and backups](https://developer.hashicorp.com/terraform/language/backend)
