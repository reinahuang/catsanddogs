## Existing VPC adoption
import {
  to = alicloud_vpc.vpc_2
  id = "vpc-uf6b9fipawrzxaogzmpce"
}

## Bulk import of existing vSwitches
import {
  for_each = local.vswitches

  to = alicloud_vswitch.subnet[each.key]
  id = each.value.vswitch_id
}