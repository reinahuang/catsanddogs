provider "alicloud" {
  region = "cn-shanghai"
  # Profile: Use the default profile from ~/.aliyun/config.json
  # RAM user: use the default user in aliyun configure list
  profile = "terraform-dev"
  #profile = "default"
}