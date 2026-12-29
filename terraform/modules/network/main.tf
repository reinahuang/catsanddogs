resource "alicloud_vpc" "main" {
  for_each = var.vpcs

  vpc_name   = each.value.vpc_name
  cidr_block = each.value.cidr_block
  tags       = var.tags
}

resource "alicloud_vswitch" "subnet" {
  for_each = local.vswitches

  vswitch_name = each.value.vswitch_name
  cidr_block   = each.value.cidr_block
  zone_id      = each.value.zone_id

  vpc_id = alicloud_vpc.main[each.value.vpc_key].id

  tags = var.tags
}