#Terraform Lab 02.5 — AI-Assisted Infrastructure Adoption

import json
import subprocess
from collections import Counter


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



if __name__ == "__main__":
    vswitches = fetch_all_vswitches()
    validate_inventory(vswitches)

    print(f"\nTotal vSwitches: {len(vswitches)}")

    for v in vswitches:
        print(
            v["VSwitchId"],
            v["VSwitchName"],
            v["CidrBlock"]
        )