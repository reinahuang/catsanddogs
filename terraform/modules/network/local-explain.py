vpcs = {
    "vpc_1": {
        "subnets": {
            "subnet_1": {"cidr": "172.16.1.0/24"},
            "subnet_2": {"cidr": "172.16.2.0/24"}
        }
    },
    "vpc_2": {
        "subnets": {
            "subnet_1": {"cidr": "10.1.1.0/24"}
        }
    }
}

vswitches = {}

for vpc_key, vpc in vpcs.items():
    for subnet_key, subnet in vpc["subnets"].items():
        name= f"{vpc_key}-{subnet_key}"
        sub_netdict = {}
        vswitches[name] = { "vpc_keys": vpc_key,
                           "cidr": subnet['cidr']
            
        }
        
print(vswitches)