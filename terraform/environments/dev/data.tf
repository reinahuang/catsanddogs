data "alicloud_caller_identity" "current" {
  lifecycle {
    #检查资源或数据源返回结果是否符合要求
    postcondition {
      condition     = self.arn == "acs:ram::1376756018818626:user/terraform-dev"
      error_message = "Unexpected Dev provider identity."
    }
  }
}

data "alicloud_vpcs" "existing" {}