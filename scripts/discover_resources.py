#Terraform Lab 02.5 — AI-Assisted Infrastructure Adoption
from pathlib import Path
import json
import subprocess
from collections import Counter

#print(f"Current module name: {__name__}")

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def get_terraform_dir(environment="dev"):
    """Return the Terraform working directory."""

    allowed_envs = {"dev", "test", "prod"}

    if environment not in allowed_envs:
        raise ValueError(f"Invalid environment: {environment}")

    terraform_dir = (
        PROJECT_ROOT / "terraform" / "environments" / environment
    )

    # 确认目标目录真实存在
    if not terraform_dir.is_dir():
        raise FileNotFoundError(
            f"Terraform directory not found: {terraform_dir}"
        )

    return terraform_dir


def fetch_page(page_number, page_size=2):
    """Fetch one page of vSwitches from Alibaba Cloud."""

    command = [
        "aliyun", "vpc", "DescribeVSwitches",
        "--RegionId", "cn-shanghai",
        "--profile", "terraform-dev",
        "--PageNumber", str(page_number),
        "--PageSize", str(page_size),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )

    return json.loads(result.stdout)


def fetch_all_vswitches(page_size=2):
    """Fetch all vSwitches with pagination."""

    # Fetch the first page
    page_number = 1
    response = fetch_page(page_number, page_size)

    total_count = response["TotalCount"]
    all_vswitches = response["VSwitches"]["VSwitch"].copy()

    if not all_vswitches and total_count > 0:
        raise RuntimeError("Unexpected empty first page")

    print(
        f"Page {page_number}: "
        f"Collected {len(all_vswitches)}/{total_count}"
    )

    # Fetch remaining pages
    while len(all_vswitches) < total_count:

        page_number += 1
        response = fetch_page(page_number, page_size)

        if response["TotalCount"] != total_count:
            raise RuntimeError("TotalCount changed during pagination")

        current_page = response["VSwitches"]["VSwitch"]

        if not current_page:
            raise RuntimeError(
                f"Unexpected empty page: {page_number}"
            )

        all_vswitches.extend(current_page)

        print(
            f"Page {page_number}: "
            f"Collected {len(all_vswitches)}/{total_count}"
        )

    if len(all_vswitches) != total_count:
        raise RuntimeError("Inventory count mismatch")

    return all_vswitches


def validate_inventory(vswitches):
    """Validate vSwitch inventory integrity."""

    id_counts = Counter(
        v["VSwitchId"] for v in vswitches
    )

    duplicates = {
        vid: count
        for vid, count in id_counts.items()
        if count > 1
    }

    if duplicates:
        raise ValueError(
            f"Duplicate VSwitch IDs detected: {duplicates}"
        )

    print("Validation passed: All VSwitch IDs are unique.")


def main():
    vswitches = fetch_all_vswitches()
    validate_inventory(vswitches)
    print(f"\nTotal vSwitches: {len(vswitches)}")

    for v in vswitches:
        print(
            v["VSwitchId"],
            v["VSwitchName"],
            v["CidrBlock"]
        )
##执行入口设计
if __name__ == "__main__":
    main()