##new for module

module "network" {
  source = "../../modules/network"

  ##vpcs所属作用域是child module,接收输入的参数名称
  vpcs = var.vpcs
  tags = local.common_tags
}
