# variables.tf
# Declare variables for Terraform configuration
variable "environment" {
  type        = string
  description = "Deployment environment"
  default     = "dev"
}


variable "vpcs" {
  description = "VPCs and their associated vSwitches(use module)"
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

variable "region" {
  type        = string
  description = "阿里云部署地域"
  default     = "cn-shanghai"
}

variable "owner" {
  type        = string
  description = "Owner of the resources"
  default     = "tf-lab"
}

variable "provider_sts" {
  type = object({
    access_key_id     = string
    access_key_secret = string
    security_token    = string
  })
  ##不显示敏感信息
  sensitive = true
  ephemeral = true
}