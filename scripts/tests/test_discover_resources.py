from unittest.mock import call, patch

import pytest

from scripts.discover_resources import (
    fetch_all_vswitches,
    get_terraform_dir,
    validate_inventory,
    PROJECT_ROOT,
    find_import_candidates,
    validate_logical_keys,
)


def test_invalid_environment():
    #Negative Test,用pytest.raises抓报错
    env = "prd"

    with pytest.raises(ValueError, match="Invalid environment"):
        get_terraform_dir(env)

def test_missing_directory():
    """Reject a valid environment with a missing directory."""

    with patch("pathlib.Path.is_dir", return_value=False):

        with pytest.raises(
            FileNotFoundError,
            match="Terraform directory not found"
        ):
            get_terraform_dir("test")

def test_valid_environment():
    """Return the correct Terraform directory for dev."""

    # Arrange
    expected = PROJECT_ROOT / "terraform" / "environments" / "dev"

    with patch("pathlib.Path.is_dir", return_value=True):

        # Act
        result = get_terraform_dir("dev")

        # Assert
        assert result == expected


def test_duplicate_vswitch_ids():
    """Reject inventory containing duplicate vSwitch IDs."""
    # Arrange: 准备测试数据
    vswitches = [
        {"VSwitchId": "vsw-001"},
        {"VSwitchId": "vsw-001"}
    ]

    # Act & Assert: 验证是否抛出预期异常
    with pytest.raises(ValueError, match="Duplicate"):
        validate_inventory(vswitches)
        
def test_unique_vswitch_ids():
    #Positive Test,不需要 pytest.raises

    vswitches = [
        {"VSwitchId": "vsw-001"},
        {"VSwitchId": "vsw-002"},
    ]

    validate_inventory(vswitches)


def test_empty_first_page():
    """Reject an empty first page when resources exist."""
    # with：上下文管理器（Context Manager）
    # patch()：临时替换函数。
    # pytest.raises()：捕获并验证异常。
    with patch("scripts.discover_resources.fetch_page") as mock_fetch_page:

        mock_fetch_page.return_value = {
            "TotalCount": 5,
            "VSwitches": {
                "VSwitch": []
            }
        }

        with pytest.raises(RuntimeError, match="Unexpected empty first page"):
            #执行真正需要测试的函数
            fetch_all_vswitches()

        assert mock_fetch_page.call_count == 1

       
def test_fetch_all_vswitches_pagination():
    """Fetch all vSwitches across multiple pages."""

    # Arrange
    page_1 = {
        "TotalCount": 5,
        "VSwitches": {
            "VSwitch": [
                {"VSwitchId": "vsw-001"},
                {"VSwitchId": "vsw-002"},
            ]
        }
    }

    page_2 = {
        "TotalCount": 5,
        "VSwitches": {
            "VSwitch": [
                {"VSwitchId": "vsw-003"},
                {"VSwitchId": "vsw-004"},
            ]
        }
    }

    page_3 = {
        "TotalCount": 5,
        "VSwitches": {
            "VSwitch": [
                {"VSwitchId": "vsw-005"},
            ]
        }
    }

    with patch("scripts.discover_resources.fetch_page") as mock_fetch_page:

        mock_fetch_page.side_effect = [page_1, page_2, page_3]

        # Act
        result = fetch_all_vswitches(page_size=2)

        # Assert: verify output
        assert len(result) == 5

        assert [v["VSwitchId"] for v in result] == [
            "vsw-001",
            "vsw-002",
            "vsw-003",
            "vsw-004",
            "vsw-005",
        ]

        # Assert: verify behavior
        assert mock_fetch_page.call_count == 3

        assert mock_fetch_page.call_args_list == [
            call(1, 2),
            call(2, 2),
            call(3, 2),
        ]


@pytest.mark.parametrize(
    "cloud_ids, managed_ids, expected_ids",
    [
        (["A", "B", "C"], ["A"], ["B", "C"]),
        (["A", "B", "C"], ["A", "B", "C"], []),
        (["A", "B", "C"], [], ["A", "B", "C"]),
        ([], [], []),
    ],
    ids=[
        "partially-managed",
        "fully-managed",
        "none-managed",
        "empty-inventory",
    ],
)
def test_find_import_candidates(cloud_ids, managed_ids, expected_ids):

    # Arrange
    cloud = [{"VSwitchId": vid} for vid in cloud_ids]

    managed = [{"vswitch_id": vid} for vid in managed_ids]

    # Act
    result = find_import_candidates(cloud, managed)

    # Assert
    assert [v["VSwitchId"] for v in result] == expected_ids
 

def test_same_name_different_ids():
    """Reject vSwitches with the same name but different IDs."""

    cloud = [
        {"VSwitchId": "vsw-001", "VSwitchName": "subnet_1"},
        {"VSwitchId": "vsw-002", "VSwitchName": "subnet_1"},
    ]

    managed = [
        {"vswitch_id": "vsw-001"}
    ]
    
    # Act
    result = find_import_candidates(cloud, managed)

    # Assert
    assert len(result) == 1
    assert result[0]["VSwitchId"] == "vsw-002"
    

def test_logical_key_conflict():
    """Reject candidates conflicting with managed resources."""

    managed = [
        {"key": "vpc_1-subnet_1"}
    ]

    result = {
        "vpc_1-subnet_1": {}
    }

    with pytest.raises(ValueError, match="Logical key conflicts"):
        validate_logical_keys(managed, result)


def test_no_logical_key_conflict():
    """Accept candidates without logical key conflicts."""

    managed = [
        {"key": "vpc_1-subnet_1"}
    ]

    result = {
        "vpc_1-subnet_2": {}
    }

    validate_logical_keys(managed, result)