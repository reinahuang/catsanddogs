output "current_identity" {
  value = {
    arn           = data.alicloud_caller_identity.current.arn
    identity_type = data.alicloud_caller_identity.current.identity_type
  }
}