

provider "alicloud" {
  region = "cn-shanghai"
  #profile = "terraform-dev"
  access_key     = var.provider_sts.access_key_id
  secret_key     = var.provider_sts.access_key_secret
  security_token = var.provider_sts.security_token
}