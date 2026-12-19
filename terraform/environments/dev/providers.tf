terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    alicloud = {
      source  = "aliyun/alicloud"
      version = "~> 1.200"
    }
  }
}

provider "alicloud" {
  region  = "cn-shanghai"
  # Profile: Use the default profile from ~/.aliyun/config.json
  # RAM user: use the default user in aliyun configure list
  profile = "default"
}