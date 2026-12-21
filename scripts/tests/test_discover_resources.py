import pytest

from scripts.discover_resources import validate_inventory


def test_duplicate_vswitch_ids():

    # Arrange: 准备测试数据
    vswitches = [
        {"VSwitchId": "vsw-001"},
        {"VSwitchId": "vsw-001"}
    ]

    # Act & Assert: 验证是否抛出预期异常
    with pytest.raises(ValueError):
        validate_inventory(vswitches)