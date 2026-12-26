terraform {
  required_version = ">= 1.10.0"

  required_providers {
    alicloud = {
      source  = "aliyun/alicloud"
      version = "= 2.7.0"
    }
  }
}
