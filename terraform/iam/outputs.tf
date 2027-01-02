output "current_identity" {
  description = "Current IAM provider identity"

  value = {
    arn           = data.alicloud_caller_identity.current.arn
    identity_type = data.alicloud_caller_identity.current.identity_type
  }
}