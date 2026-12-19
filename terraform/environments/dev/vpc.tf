resource "alicloud_vpc" "vpc_1" {

  # 请补充 VPC Name
  vpc_name = "catsanddogs_vpc_1"

  # 请补充 CIDR Block
  cidr_block = "172.16.0.0/12"

  # 请补充 Tags
  tags = {
    Environment = var.environment
    Owner       = "tf-lab"
  }

}