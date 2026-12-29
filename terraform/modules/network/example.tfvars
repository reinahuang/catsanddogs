vpcs = {
  vpc_1 = {
    vpc_name   = "catsanddogs_vpc_1"
    cidr_block = "172.16.0.0/12"

    subnets = {
      subnet_1 = {
        vswitch_name = "subnet_1"
        cidr_block   = "172.16.1.0/24"
        zone_id      = "cn-shanghai-g"
      }

      subnet_2 = {
        vswitch_name = "subnet_2"
        cidr_block   = "172.16.2.0/24"
        zone_id      = "cn-shanghai-g"
      }

      subnet_3 = {
        vswitch_name = "subnet_3"
        cidr_block   = "172.16.3.0/24"
        zone_id      = "cn-shanghai-g"
      }
    }
  }

  vpc_2 = {
    vpc_name   = "catsanddogs_vpc_2"
    cidr_block = "10.0.0.0/8"

    subnets = {
      subnet_1 = {
        vswitch_name = "subnet_1"
        cidr_block   = "10.1.1.0/24"
        zone_id      = "cn-shanghai-a"
      }

      subnet_2 = {
        vswitch_name = "subnet_2"
        cidr_block   = "10.1.2.0/24"
        zone_id      = "cn-shanghai-a"
      }
    }
  }
}

tags = {
  Environment = "dev"
  Owner       = "tf-lab"
}
