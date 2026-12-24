'''
usage:
python scripts/review_plan.py \
  --plan terraform/environments/dev/bulk-import-vswitch.tfplan \
  --allowed terraform/allowed/dev-vswitch-import.json
echo $?
'''

import argparse
import json
import subprocess
import sys

from pathlib import Path

def load_terraform_plan(plan_path):
    """Load a saved Terraform plan as JSON."""

    plan_path = Path(plan_path).resolve()

    if not plan_path.is_file():
        raise FileNotFoundError(
            f"Terraform plan not found: {plan_path}"
        )

    result = subprocess.run(
        ["terraform", "show", "-json", plan_path.name],
        cwd=plan_path.parent,
        capture_output=True,
        text=True,
        check=True
    )

    return json.loads(result.stdout)

def load_allowed_imports(allowed_path):
    """Load allowed import mappings from JSON."""

    allowed_path = Path(allowed_path)

    if not allowed_path.is_file():
        raise FileNotFoundError(
            f"Allowed file not found: {allowed_path}"
        )

    allowed = json.loads(
        allowed_path.read_text(encoding="utf-8")
    )

    if not isinstance(allowed, dict):
        raise ValueError("Allowed scope must be valid and type is dictionary")

    for address, import_id in allowed.items():
        if not isinstance(address, str) or not address.strip():
            raise ValueError("Invalid resource address")

        if not isinstance(import_id, str) or not import_id.strip():
            raise ValueError("Invalid import ID")

    if len(set(allowed.values())) != len(allowed):
        raise ValueError("Duplicate allowed import ID")

    return allowed

def extract_import_mapping(plan):
    """Extract resource address and import ID mappings."""

    result = {}
    seen_ids = set()

    for resource in plan["resource_changes"]:

        # 1. 获取 importing 信息
        importing = resource["change"].get("importing")

        # 2. 跳过不需要 Import 的资源
        if importing is None:
            continue

        # 3. 获取 Resource Address 和 Import ID
        resource_address = resource["address"]
        import_id = importing["id"]

        # 4. 检查重复 Address
        if resource_address in result:
            raise ValueError(
                f"Duplicate resource address: {resource_address}"
            )

        # 5. 检查重复 ID
        if import_id in seen_ids:
            raise ValueError(
                f"Duplicate import ID: {import_id}"
            )

        # 6. 写入 Dictionary
        result[resource_address] = import_id
        seen_ids.add(import_id)

    return result

def validate_import_plan(plan, allowed_imports):
    """Validate an import-only Terraform plan."""

    # 1. 检查 Plan 是否完整、可执行
    if (
        plan.get("errored") is not False
        or plan.get("complete") is not True
        or plan.get("applyable") is not True
    ):
        raise ValueError("Invalid or incomplete Terraform plan")

    # 2. 禁止未批准的资源操作
    for resource in plan["resource_changes"]:
        actions = resource["change"]["actions"]
        address = resource["address"]

        if actions != ["no-op"]:
            raise ValueError(
                f"Unexpected action: {address} -> {actions}"
            )

    # 3. 提取实际 Import Mapping
    actual_imports = extract_import_mapping(plan)

    # 4. 检查审批记录与实际 Mapping
    if actual_imports != allowed_imports:
        raise ValueError("Import mapping mismatch")

    return True


def main():
    """Run Terraform import plan review."""

    parser = argparse.ArgumentParser(
        description="Review a Terraform import-only plan"
    )

    parser.add_argument(
        "--plan",
        required=True,
        help="Path to saved Terraform plan"
    )

    parser.add_argument(
        "--allowed",
        default=None,
        help="Optional path to allowed import mappings"
    )

    args = parser.parse_args()

    try:
        plan = load_terraform_plan(args.plan)

        if args.allowed is None:
            allowed = {}
        else:
            allowed = load_allowed_imports(args.allowed)

        validate_import_plan(plan, allowed)

        actual = extract_import_mapping(plan)

        print("========== PLAN REVIEW ==========")
        print("Allowed imports:", len(allowed))
        print("Actual imports:", len(actual))
        print("Mapping validation: PASSED")
        print("Resource action validation: PASSED")
        print("Human approval: REQUIRED")

        return 0

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.CalledProcessError
    ) as error:

        print("PLAN REVIEW FAILED", file=sys.stderr)
        print(error, file=sys.stderr)

        return 1


if __name__ == "__main__":
    #0成功 1失败
    sys.exit(main())

