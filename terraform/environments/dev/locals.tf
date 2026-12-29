#locals.tf 负责定义数据。
#数据结构自己定义
locals {
  #经常用的tags单独封装
  common_tags = {
    Environment = var.environment
    Owner       = var.owner
  }

}