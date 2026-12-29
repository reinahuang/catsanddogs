output "vpc_ids" {
  description = "VPC IDs indexed by VPC key"

  value = {
    for key, vpc in alicloud_vpc.main :
    key => vpc.id
  }
}

output "vswitch_ids" {
  description = "vSwitch IDs indexed by subnet key"

  value = {
    for key, vswitch in alicloud_vswitch.subnet :
    key => vswitch.id
  }
}
