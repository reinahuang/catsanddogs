resource "alicloud_oss_bucket" "remote_state" {
  bucket = "catsanddogs-terraform-remote-state01"
  #alicloud上选的存储类型
  storage_class   = "Standard"
  redundancy_type = "LRS"
  ## Provider-level protection:是否强制清空 Bucket
  force_destroy = false
  #Attribute
  tags = {
    Project   = "catsanddogs"
    Owner     = "tf-lab"
    ManagedBy = "Terraform"
    Purpose   = "RemoteState"
  }


  lifecycle {
    #Terraform Core-level protection:
    #只要在 terraform plan 或 apply 时发现这个资源将会被删除或重建（destroy / replace）
    #Terraform 会直接报错拦截，根本不会向阿里云发删除请求。
    prevent_destroy = true

    # Managed by standalone Terraform resources
    ignore_changes = [
      versioning,
      server_side_encryption_rule
    ]
  }

  dynamic "lifecycle_rule" {
    for_each = local.state_retention_days
    #默认迭代器是block的名字
    #iterator = lifecycle_rule

    content {
      enabled = true
      id      = "${lifecycle_rule.key}-cleanup-noncurrent-state-versions"
      prefix  = "${lifecycle_rule.key}/"

      noncurrent_version_expiration {
        days = lifecycle_rule.value
      }
    }
  }

}

resource "alicloud_oss_bucket_versioning" "remote_state" {
  #Implicit Dependency（隐式依赖）: 这个资源依赖于 alicloud_oss_bucket.remote_state
  bucket = alicloud_oss_bucket.remote_state.bucket

  status = "Enabled"

}

resource "alicloud_oss_bucket_server_side_encryption" "remote_state" {

  bucket        = alicloud_oss_bucket.remote_state.bucket
  sse_algorithm = "AES256"

}

resource "alicloud_oss_bucket_acl" "remote_state" {

  bucket = alicloud_oss_bucket.remote_state.bucket
  acl    = "private"

}

#Cloud layer: Block Public Access 可以理解为针对公共访问的总闸门
resource "alicloud_oss_bucket_public_access_block" "remote_state" {
  bucket              = alicloud_oss_bucket.remote_state.bucket
  block_public_access = true
}