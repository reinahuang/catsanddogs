# Move the first VPC into the network module
moved {
  from = alicloud_vpc.vpc_1
  to   = module.network.alicloud_vpc.main["vpc_1"]
}

# Move the second VPC into the network module
moved {
  from = alicloud_vpc.vpc_2
  to   = module.network.alicloud_vpc.main["vpc_2"]
}

# Move all existing vSwitch instances
moved {
  from = alicloud_vswitch.subnet
  to   = module.network.alicloud_vswitch.subnet
}
