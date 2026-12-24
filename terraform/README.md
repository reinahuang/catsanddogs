# CatsAndDogs 🐾

CatsAndDogs is a cloud-native application with separate frontend and backend services. This repository brings together container builds, Kubernetes deployment manifests and an Alibaba Cloud networking lab.

## Case study · Recovering Terraform state on Alibaba Cloud

I accidentally deleted the VMware VM that held my local Terraform state. The network was still running, but the configuration in Git was incomplete. I needed to identify the existing resources and restore Terraform management without recreating them.

I inventoried the network in Shanghai, compared cloud IDs with the dev state and imported two VPCs. A pilot import of two vSwitches revealed that the configuration would remove their tags. I corrected the resource definition before applying the plan. For the remaining three vSwitches, a Python script generated HCL for review. A second script checked the exact address-to-ID mappings in the saved plan.

| Dev environment | After pilot | After final batch |
|---|---:|---:|
| vSwitches visible in the cloud | 5 | 5 |
| vSwitches managed by Terraform | 2 | 5 |
| vSwitches awaiting adoption | 3 | 0 |

The final batch planned three imports and zero creates, updates or destroys. After the import, a fresh plan returned exit code 0 and an independent inventory comparison found no remaining candidates in scope.

### Engineering notes

1. [Brownfield adoption](docs/terraform/01-brownfield-adoption.md) covers pagination, resource identity, the tag issue and recovery checks.
2. [State and drift](docs/terraform/02-state-and-drift.md) compares normal and refresh-only plans and documents a failed prediction about explicit IDs.
3. [Automated plan review](docs/terraform/03-automated-plan-review.md) explains why an import can show up as `no-op` and how a verification plan exposed a gap in the test suite.

### Run the Python tests

From the repository root, use a Python 3.12 virtual environment with pip available.

```bash
python -m pip install -r scripts/requirements-dev.txt
python -m pytest scripts/tests/ -v
```

The recorded run passed 26 tests covering discovery and plan review. These tests use synthetic inputs and mocks. The cloud inventory and fresh Terraform plan provided additional evidence for the dev environment.

### Scope and limitations

The lab used local state. Remote storage and recovery drills are planned. The reviewer checks import-only changes against a supplied scope file. Independent approval enforcement and checks for resources managed by other stacks remain open. The recorded reviewer also rejects a valid zero-change verification plan. See the [review findings](docs/terraform/03-automated-plan-review.md) before using it in CI.

## Application and delivery

| Path | Purpose |
|---|---|
| `frontend/`, `backend/` | Application services and container definitions |
| `.github/workflows/` | GitHub Actions workflows for image builds and publishing to GHCR |
| `k8s/` | Kubernetes manifests and Flux configuration |
| `helm/`, `argocd/` | Helm and Argo CD deployment configurations |
| `terraform/environments/dev/` | Terraform root module used for the network recovery |
| `terraform/allowed/` | Address-to-ID mappings used for import review |
| `scripts/` | Python discovery, plan review and automated tests |
| `docs/terraform/` | Recovery case study and experiment notes |

## Local data and publication

Keep state, plan files, credentials and generated inventory out of version control. Review any real cloud identifiers before sharing the repository. The Git history secret scan is still pending.
