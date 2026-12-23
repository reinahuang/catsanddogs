import pytest

from scripts.review_plan import (
    extract_import_mapping,
    validate_import_plan,
)


def make_resource(address, import_id=None, actions=None):
    """Build a simulated Terraform resource change."""

    change = {
        "actions": ["no-op"] if actions is None else actions
    }

    if import_id is not None:
        change["importing"] = {"id": import_id}

    return {
        "address": address,
        "change": change
    }


def make_plan(resources):
    """Build a simulated Terraform plan."""

    return {
        "errored": False,
        "complete": True,
        "applyable": True,
        "resource_changes": resources
    }


def test_valid_import_plan():
    plan = make_plan([
        make_resource("subnet_1", "vsw-001"),
        make_resource("subnet_2", "vsw-002"),
        make_resource("existing_vpc")
    ])

    approved = {
        "subnet_1": "vsw-001",
        "subnet_2": "vsw-002"
    }

    assert validate_import_plan(plan, approved) is True


def test_duplicate_import_id():
    plan = make_plan([
        make_resource("subnet_1", "vsw-001"),
        make_resource("subnet_2", "vsw-001")
    ])

    with pytest.raises(ValueError, match="Duplicate import ID"):
        extract_import_mapping(plan)


def test_duplicate_address():
    plan = make_plan([
        make_resource("subnet_1", "vsw-001"),
        make_resource("subnet_1", "vsw-002")
    ])

    with pytest.raises(ValueError, match="Duplicate resource address"):
        extract_import_mapping(plan)


def test_swapped_mapping():
    plan = make_plan([
        make_resource("subnet_1", "vsw-002"),
        make_resource("subnet_2", "vsw-001")
    ])

    approved = {
        "subnet_1": "vsw-001",
        "subnet_2": "vsw-002"
    }

    with pytest.raises(ValueError, match="Import mapping mismatch"):
        validate_import_plan(plan, approved)


@pytest.mark.parametrize("actions", [
    ["create"],
    ["update"],
    ["delete"],
    ["delete", "create"],
    ["create", "delete"],
    ["forget"],
    ["unknown"]
])
def test_unexpected_actions(actions):
    plan = make_plan([
        make_resource("subnet_1", "vsw-001", actions)
    ])

    approved = {"subnet_1": "vsw-001"}

    with pytest.raises(ValueError, match="Unexpected action"):
        validate_import_plan(plan, approved)


def test_incomplete_plan():
    plan = make_plan([])
    plan["complete"] = False

    with pytest.raises(ValueError, match="Invalid or incomplete"):
        validate_import_plan(plan, {})