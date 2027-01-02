import {
  to = alicloud_ram_policy.dev_state_access
  id = "TerraformBackendDevStateAccess"
}

import {
  to = alicloud_ram_policy.dev_state_lock
  id = "TerraformBackendDevStateLock"
}

# Import existing OSS policy attachment
import {
  to = alicloud_ram_user_policy_attachment.dev_state_access
  id = "user:TerraformBackendDevStateAccess:Custom:terraform-backend-dev"
}

# Import existing OTS policy attachment
import {
  to = alicloud_ram_user_policy_attachment.dev_state_lock
  id = "user:TerraformBackendDevStateLock:Custom:terraform-backend-dev"
}

import {
  to = alicloud_ram_user.terraform_dev
  id = 204966297664585239
}

import {
  to = alicloud_ram_user.terraform_backend_dev
  id = 202986298206725381
}