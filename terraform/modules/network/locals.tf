locals {
  # Step 1: Build nested subnet lists
  nested_subnets = [
    for vpc_key, vpc in var.vpcs : [
      for subnet_key, subnet in vpc.subnets : {
        key          = "${vpc_key}-${subnet_key}"
        vpc_key      = vpc_key
        vswitch_name = subnet.vswitch_name
        cidr_block   = subnet.cidr_block
        zone_id      = subnet.zone_id
      }
    ]
  ]

  # Step 2: Flatten nested lists
  flat_subnets = flatten(local.nested_subnets)

  # Step 3: Build a map for resource for_each
  vswitches = {
    for subnet in local.flat_subnets :
    subnet.key => subnet
  }
}