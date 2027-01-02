##data.tf 用来查询并验证 Provider 实际使用的身份。
data "alicloud_caller_identity" "current" {
  lifecycle {
    #防止 Terraform 使用错误的身份执行操作
    postcondition {
      condition = (
        self.arn ==
        "acs:ram::1376756018818626:user/terraform-iam-admin"
      )

      error_message = "Unexpected IAM provider identity."
    }
  }
}