# OSS state access
resource "alicloud_ram_user_policy_attachment" "dev_state_access" {
  policy_name = alicloud_ram_policy.dev_state_access.policy_name
  policy_type = "Custom"
  user_name   = alicloud_ram_user.terraform_backend_dev.name

  lifecycle {
    prevent_destroy = true
  }

}

# OTS state locking
resource "alicloud_ram_user_policy_attachment" "dev_state_lock" {
  policy_name = alicloud_ram_policy.dev_state_lock.policy_name
  policy_type = "Custom"
  user_name   = alicloud_ram_user.terraform_backend_dev.name

  lifecycle {
    prevent_destroy = true
  }
}
