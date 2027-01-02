resource "alicloud_ots_instance" "state_lock" {
  name = "cd-tflock-01"
  # default to HighPerformance
  instance_type = "Capacity"
  description   = "Remote-state instance"
  #VPC for CI/CD
  network_type_acl = ["INTERNET", "VPC"]

  tags = {
    Project   = "catsanddogs"
    Owner     = "tf-lab"
    ManagedBy = "Terraform"
    Purpose   = "StateLocking"
  }

  lifecycle {
    # 请补充删除保护
    prevent_destroy = true
  }
}

resource "alicloud_ots_table" "state_lock" {

  instance_name = alicloud_ots_instance.state_lock.name
  table_name    = "terraform_locks"
  max_version   = 1
  time_to_live  = -1

  primary_key {
    name = "LockID"
    type = "String"
  }

  lifecycle {
    # 请补充删除保护
    prevent_destroy = true
  }
}

resource "alicloud_ots_table" "iam_state_lock" {
  instance_name = alicloud_ots_instance.state_lock.name
  table_name    = "terraform_iam_locks"

  max_version  = 1
  time_to_live = -1

  primary_key {
    name = "LockID"
    type = "String"
  }

  lifecycle {
    prevent_destroy = true
  }
}