terraform {
  backend "oss" {
    bucket              = "catsanddogs-terraform-remote-state01"
    region              = "cn-shanghai"
    prefix              = "dev"
    key                 = "terraform.tfstate"
    tablestore_endpoint = "https://cd-tflock-01.cn-shanghai.ots.aliyuncs.com"
    tablestore_table    = "terraform_locks"
  }
}
