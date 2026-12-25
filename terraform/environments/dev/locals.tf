#locals.tf 负责定义数据。
#数据结构自己定义
locals {
  #经常用的tags单独封装
  common_tags = {
    Environment = var.environment
    Owner       = var.owner
  }

  ##vswitches定义
  vswitches = {
    "vpc_1-subnet_1" = {
      vswitch_name = "subnet_1"
      vswitch_id   = "vsw-uf67tr5gfu4rd6aevx9it"
      cidr_block   = "172.16.1.0/24"
      zone_id      = "cn-shanghai-g"
      vpc_id       = alicloud_vpc.vpc_1.id
    }
    "vpc_2-subnet_1" = {
      vswitch_name = "subnet_1"
      vswitch_id   = "vsw-uf67fnnql09ol5bm3jkgp"
      cidr_block   = "10.1.1.0/24"
      zone_id      = "cn-shanghai-a"
      vpc_id       = alicloud_vpc.vpc_2.id
    }

    "vpc_1-subnet_2" = {
      vswitch_name = "subnet_2"
      vswitch_id   = "vsw-uf6ugjrvvwkq7rh8qawx7"
      cidr_block   = "172.16.2.0/24"
      zone_id      = "cn-shanghai-g"
      vpc_id       = alicloud_vpc.vpc_1.id
    }

    "vpc_1-subnet_3" = {
      vswitch_name = "subnet_3"
      vswitch_id   = "vsw-uf6fe1t0ld4zudwhvhd9q"
      cidr_block   = "172.16.3.0/24"
      zone_id      = "cn-shanghai-g"
      vpc_id       = alicloud_vpc.vpc_1.id
    }

    "vpc_2-subnet_2" = {
      vswitch_name = "subnet_2"
      vswitch_id   = "vsw-uf6rqf687cu9c068gr4dg"
      cidr_block   = "10.1.2.0/24"
      zone_id      = "cn-shanghai-a"
      vpc_id       = alicloud_vpc.vpc_2.id
    }
  }

}