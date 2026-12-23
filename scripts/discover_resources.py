#discover_resources.py
#Terraform Lab 02.5 — AI-Assisted Infrastructure Adoption
from datetime import datetime
from pathlib import Path
import json
import subprocess
from collections import Counter,defaultdict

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
    ## fetch data from Alicloud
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

def get_managed_vswitches(environment="dev"):
    """Read managed vSwitches from Terraform state."""

    terraform_dir = get_terraform_dir(environment)

    result = subprocess.run(
        ["terraform", "show", "-json"],
        cwd=terraform_dir,
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )

    state = json.loads(result.stdout)

    resources = state["values"]["root_module"]["resources"]

    managed_vswitches = [
        {
            "address": r["address"],
            "key": r["index"],
            "vswitch_id": r["values"]["id"],
            "vswitch_name": r["values"]["vswitch_name"],
            "vpc_id": r["values"]["vpc_id"],
            "cidr_block": r["values"]["cidr_block"],
        }
        for r in resources
        if r["mode"] == "managed"
        and r["type"] == "alicloud_vswitch"
    ]

    return managed_vswitches

def get_managed_vpcs(environment="dev"):
    """Read managed VPCs from Terraform state."""

    terraform_dir = get_terraform_dir(environment)

    result = subprocess.run(
        ["terraform", "show", "-json"],
        cwd=terraform_dir,
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )

    state = json.loads(result.stdout)

    resources = state["values"]["root_module"]["resources"]
    #print(resources[-1])
    managed_vpcs = [
        {   "index": r.get("index", r["name"]),
            "address": r["address"],
            "vpc_id": r["values"]["id"],
            "vpc_name": r["values"]["name"],
            "cidr_block": r["values"]["cidr_block"],
        }
        for r in resources
        if r["mode"] == "managed"
        and r["type"] == "alicloud_vpc"
    ]

    return managed_vpcs


def find_import_candidates(cloud_vswitches, managed_vswitches):
    """Find vSwitches not managed by the current Terraform state."""

    # Build an index of cloud resources
    cloud_map = {
        item["VSwitchId"]: item
        for item in cloud_vswitches
    }

    # Extract Terraform-managed resource IDs
    managed_ids = {
        vswitch["vswitch_id"]
        for vswitch in managed_vswitches
    }

    # Calculate the set difference
    #Dictionary 的 Key 天然具有唯一性,所以不用去重set(cloud_map.keys())
    candidate_ids = cloud_map.keys() - managed_ids

    # Retrieve complete resource records
    import_candidates = [
        cloud_map[vid] for vid in sorted(candidate_ids)
    ]

    return import_candidates


def build_vswitch_config(vswitch_candidates, vpc_map):
    """Transform import candidates into Terraform configuration data."""
    result ={}
    for vswitch in vswitch_candidates:
        # 1. 获取 VPC ID
        vpc_id = vswitch["VpcId"]
        # 2. 检查 VPC ID 是否存在于 vpc_map
        if vpc_id not in vpc_map:
            raise ValueError(f"Unmanaged VPC: {vpc_id}")
        # 3. 获取对应的 VPC 信息
        vpc_info = vpc_map[vpc_id]
        # 4. 生成 Logical Key
        logical_key = f'{vpc_info["index"]}-{vswitch["VSwitchName"]}'
        # 5. 检查 Logical Key 是否重复
        if logical_key in result:
            raise ValueError(f"Duplicate Logical Key: {logical_key}")
        # 6. 生成 Terraform Reference
        vpc_reference = f'{vpc_info["address"]}.id'
        # 7. 构建 Nested Dictionary
        result[logical_key] ={
            "vswitch_name": vswitch["VSwitchName"],
            "vswitch_id": vswitch["VSwitchId"],
            "cidr_block": vswitch["CidrBlock"],
            "zone_id": vswitch["ZoneId"],
            "vpc_id": vpc_reference
        }
    
    return dict(sorted(result.items()))  # Sort by logical_key for consistent output


def validate_logical_keys(managed, candiate_vswitches_config):
    """Detect logical key conflicts with Terraform-managed resources."""
    managed_keys = { v["key"] for v in managed }
    candidate_keys = candiate_vswitches_config.keys()
    conflicts = managed_keys & candidate_keys
    if conflicts:
        raise ValueError(f"Logical key conflicts detected: {sorted(conflicts)}")


def render_vswitch_hcl(candiate_vswitches_config):
    """Render vSwitch configuration as Terraform HCL."""

    lines = []

    for logical_key, config in candiate_vswitches_config.items():

        # 1. 生成 Logical Key 和左大括号
        lines.append(f'"{logical_key}" = {{')

        # 2. 生成 vswitch_name
        lines.append(f'  vswitch_name = "{config["vswitch_name"]}"')

        # 3. 生成 vswitch_id
        lines.append(f'  vswitch_id = "{config["vswitch_id"]}"')

        # 4. 生成 cidr_block
        lines.append(f'  cidr_block = "{config["cidr_block"]}"')

        # 5. 生成 zone_id
        lines.append(f'  zone_id = "{config["zone_id"]}"')

        # 6. 生成 vpc_id (Terraform Reference)
        #lines.append(f'  vpc_id = "{config["vpc_id"]}"')
        lines.append(f'  vpc_id = {config["vpc_id"]}')

        # 7. 生成右大括号
        lines.append('}')

        # 8. 添加空行
        lines.append('')
        

    return "\n".join(lines)

def save_hcl_artifact(hcl, environment="dev"):
    """Save generated HCL for manual review."""
    allowed_envs = {"dev", "test", "prod"}

    if environment not in allowed_envs:
        raise ValueError(f"Invalid environment: {environment}")
    # 1. 获取项目根目录
    ##PROJECT_ROOT
    # 2. 构建 artifacts/terraform/dev 目录路径
    hcl_dir = PROJECT_ROOT / "artifacts" / "terraform" / environment
    # 3. 创建目录
    ##自动创建上级目录，目录已存在时不报错
    hcl_dir.mkdir(parents=True, exist_ok=True)
    # 4. 构建 vswitch_candidates.hcl 文件路径
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"vswitch_candidates_to_be_reviewed_{timestamp}.hcl"
    output_path = hcl_dir / output_file
    # 5. 写入文件
    output_path.write_text(hcl, encoding="utf-8")
    # 6. 返回文件路径
    return output_path


def main():
    # Step 1: 获取云上资源
    cloud = fetch_all_vswitches()
    validate_inventory(cloud)
    print(f'Cloud vSwitch Resources: {len(cloud)}')
    
    # Step 2: 获取 Terraform 已管理资源
    managed = get_managed_vswitches()
    print(f'Managed vSwitch Resources: {len(managed)}')
    
     # Step 3: 识别待接管资源
    vswitch_candidates = find_import_candidates(cloud, managed)
    print(f'Import vSwitch Candidates: {len(vswitch_candidates)}')
     # Step 4: 建立 VPC Mapping(来自terraform state)
    vpcs = get_managed_vpcs()
    vpc_map = {
        vpc["vpc_id"]: vpc
        for vpc in vpcs
    }
    # Step 5: vswitch转换 Terraform 配置数据
    candiate_vswitches_config = build_vswitch_config(vswitch_candidates, vpc_map)
    validate_logical_keys(managed, candiate_vswitches_config)
    #print("\nImport Candidates:")
    #print(json.dumps(candiate_vswitches_config, indent=4))
    if candiate_vswitches_config:
        hcl = render_vswitch_hcl(candiate_vswitches_config)
        print("\nGenerated Terraform Configuration to be reviewed:\n")
        print(hcl)
        # Step 6: 输出供人工审核
        save_path = save_hcl_artifact(hcl,'dev')
        print(f"\nTerraform HCL saved to: {save_path}")
    else:
        print("\nNo new vSwitch candidates found for import.")
    
    



##执行入口设计
if __name__ == "__main__":
    main()