terraform {
  backend "oss" {
    #这里不能用Implicit Dependency（隐式依赖）
    #因为Terraform 在初始化 Backend 时，还不能使用 Resource、Local 或 Input Variable 等配置中的值。
    bucket  = "catsanddogs-terraform-remote-state01"
    region  = "cn-shanghai"
    prefix  = "dev"
    key     = "terraform.tfstate"
    profile = "terraform-backend-dev"

    ## State Locking
    tablestore_endpoint = "https://cd-tflock-01.cn-shanghai.ots.aliyuncs.com"
    tablestore_table    = "terraform_locks"
  }
}