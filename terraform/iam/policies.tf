resource "alicloud_ram_policy" "dev_state_access" {
  policy_name = "TerraformBackendDevStateAccess"

  description = ""

  policy_document = file(
    "${path.module}/policies/dev-state-access.json"
  )

  lifecycle {
    prevent_destroy = true
  }
}

resource "alicloud_ram_policy" "dev_state_lock" {
  policy_name = "TerraformBackendDevStateLock"

  description = "Dev state lock"

  policy_document = file(
    "${path.module}/policies/dev-state-lock.json"
  )

  lifecycle {
    prevent_destroy = true
  }
}
