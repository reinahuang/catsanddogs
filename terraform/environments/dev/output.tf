output "current_identity" {
  value = {
    arn           = data.alicloud_caller_identity.current.arn
    identity_type = data.alicloud_caller_identity.current.identity_type
  }
}

output "existing_vpcs" {
  value = [
    for vpc in data.alicloud_vpcs.existing.vpcs : {
      id         = vpc.id
      name       = vpc.vpc_name
      cidr_block = vpc.cidr_block
    }
  ]
}