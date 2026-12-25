#vswitch.tf 负责定义资源。
#数据结构由terraform providers schema 定义，参考 https://registry.terraform.io/providers/aliyun/alicloud/latest/docs/resources/vswitch
#查看用terraform providers schema -json |jq 'keys'
resource "alicloud_vswitch" "subnet" {
  for_each     = local.vswitches
  #默认迭代器的名字叫each：iterator = each
  
  vswitch_name = each.value.vswitch_name
  cidr_block   = each.value.cidr_block
  zone_id      = each.value.zone_id
  vpc_id       = each.value.vpc_id
  tags = merge(
    local.common_tags
  )
}