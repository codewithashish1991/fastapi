terraform {
	required_provider {
		aws = {
			source = "hashicorp/aws"
			version = "5.54.1"
		}
	}
}

provider "aws" {
	region = "ap-south-1"
}

resource "aws_instance" "myserver" {
	ami = "ami-0861f4e788f5069dd"
	instance_type = "t2.micro"
	tags = {
		Name = "MyServer"
	}
}