##variables.tf
##数据结构
variable "vpcs" {
  description = "VPCs and their associated vSwitches"

  type = map(object({
    vpc_name   = string
    cidr_block = string

    subnets = map(object({
      vswitch_name = string
      cidr_block   = string
      zone_id      = string
    }))
  }))
}

variable "tags" {
  description = "Common tags applied to all network resources"

  type    = map(string)
  default = {}
}