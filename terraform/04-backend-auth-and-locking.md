# Who is Terraform running as?

[Project overview](../../README.md) · [Migration evidence](05-dev-state-migration.md)

My first successful OSS connection hid a permissions problem. The backend could read the test state, but the provider was also running as the backend user. I caught it before migrating the dev network by asking the provider to report its own identity.

**Test setup** — Terraform 1.17.3, Alicloud provider 2.7.0, Alibaba Cloud CLI with OAuth profiles, Bash and jq in WSL. The probe used a separate object at `dev/backend-probe/terraform.tfstate`. Its only initial output was a test string. No VPCs or vSwitches were needed.

## Two consumers of credentials

| Component | Intended RAM identity | Responsibility |
|---|---|---|
| Bootstrap provider | `terraform-operator` | Create and configure OSS and TableStore |
| Dev backend | `terraform-backend-dev` | Read and write approved dev objects and operate the lock table |
| Dev provider | `terraform-dev` | Manage the Shanghai network within its RAM permissions |

```mermaid
flowchart TB
    W["Dev wrapper"] --> B["STS environment variables"]
    W --> P["Ephemeral provider_sts input"]
    B --> T["Terraform OSS backend"]
    P --> A["Alicloud provider"]
    T --> O["OSS state object"]
    T --> L["TableStore lock and digest"]
    A --> N["2 VPCs and 5 vSwitches"]
```

The diagram shows the intended flow. Both credential sets are accessible within the same process environment. This design controls credential selection, but it does not isolate untrusted code.

## Three failures that looked similar

| Observation | Test and decision |
|---|---|
| CLI returned `AccessDenied` for the dev prefix | The policy existed but was unattached. After attaching it, dev listing worked. Prod, bootstrap and account-wide bucket listing still failed as intended. These checks covered listing only. |
| CLI listing worked, but backend initialization returned `InvalidAccessKeyId` | I kept the same user and object path, removed the backend profile setting and passed the full STS triplet explicitly. Initialization and a test write succeeded. This narrowed the issue to credential handling. It did not establish exactly which field the backend had missed. |
| The provider returned the backend user's ARN | With the backend credentials exported, a configured provider profile alone did not select the intended identity in this setup. I supplied the provider's own STS values explicitly and repeated the identity check. |

The wrapper calls `GetCallerIdentity` for each profile before exporting credentials. It checks the expected ARN and the expiry recorded in the CLI cache. A successful CLI call alone did not guarantee that the cache passed the expiry check. The project wrapper requires more than five minutes remaining. That is a start-up check. An already running process can still outlive its credentials.

## What proved the identity change?

I used `data.alicloud_caller_identity.current.arn` to observe the identity inside the provider. The ARN changed from the backend user to the expected dev user. The wrapper's two CLI messages alone could not prove that.

The provider accepts three explicit fields. The wrapper supplies their values through `TF_VAR_provider_sts`. The following excerpt shows the binding.

```hcl
provider "alicloud" {
  region         = "cn-shanghai"
  access_key     = var.provider_sts.access_key_id
  secret_key     = var.provider_sts.access_key_secret
  security_token = var.provider_sts.security_token
}
```

The input uses `sensitive = true` for redaction and `ephemeral = true` to keep its value out of saved plans and state. It requires Terraform 1.10 or newer. Supply fresh credentials for each command. Never print the profile contents to troubleshoot an expiry.

## How I tested locking

The table has a string primary key named `LockID`. I initially granted `ots:PutRow`, `ots:GetRow` and `ots:DeleteRow`. Initialization reached the table and failed while describing it. Adding `ots:DescribeTable` on the same table resolved that failure. The backend user did not need to create or delete the table.

I first edited the wrong root module. A successful plan gave me false confidence. Checking the initialized backend metadata exposed which endpoint, table and prefix Terraform was actually using. A separate console test produced no observable contention. One run also stopped in the wrapper before Terraform started.

For a reproducible test I used two terminals against the **same probe object**.

1. Add a temporary output in the probe. Start an interactive apply and leave it at the approval prompt.
2. While A waits, inspect TableStore and run a second plan with `-lock-timeout=10s` in B. Check for a lock acquisition error. An authentication error also returns a nonzero status and would invalidate the test.
3. Answer `no` in A. The lock row disappears. The row ending in `-md5` remains for consistency checking.
4. Retry B. The temporary output still produces a change until the test file is removed.

The lock protects clients using the same state and locking mechanism. A stale local copy or direct OSS write bypasses that coordination. Table-level row permissions can also reach other locks in a shared table. Separate tables are worth considering before onboarding production.

## References

- [HashiCorp OSS backend](https://developer.hashicorp.com/terraform/language/backend/oss)
- [Terraform ephemeral inputs](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)
- [Alibaba Cloud CLI OAuth credentials](https://www.alibabacloud.com/help/en/cli/oauth-credentials)
