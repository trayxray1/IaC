# Main Terraform configuration for development environment
terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
  
  default_tags {
    tags = {
      Environment = var.environment
      Project     = var.project_name
      ManagedBy   = "Terraform"
    }
  }
}

# Data sources
data "aws_availability_zones" "available" {
  state = "available"
}

data "aws_caller_identity" "current" {}

# VPC Module
module "vpc" {
  source = "../../modules/vpc"
  
  environment     = var.environment
  project_name    = var.project_name
  vpc_cidr        = var.vpc_cidr
  azs             = data.aws_availability_zones.available.names
  private_subnets = var.private_subnets
  public_subnets  = var.public_subnets
  
  enable_nat_gateway = true
  enable_vpn_gateway = false
  enable_dns_hostnames = true
  enable_dns_support   = true
}

# Security Groups Module
module "security_groups" {
  source = "../../modules/security-groups"
  
  vpc_id = module.vpc.vpc_id
  environment = var.environment
}

# EC2 Instances Module
module "ec2" {
  source = "../../modules/ec2"
  
  environment = var.environment
  project_name = var.project_name
  
  vpc_id = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnet_ids
  public_subnet_ids = module.vpc.public_subnet_ids
  
  security_group_ids = {
    web = module.security_groups.web_sg_id
    app = module.security_groups.app_sg_id
    db  = module.security_groups.db_sg_id
  }
  
  instance_type = var.instance_type
  key_name = var.key_name
}

# RDS Module
module "rds" {
  source = "../../modules/rds"
  
  environment = var.environment
  project_name = var.project_name
  
  vpc_id = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnet_ids
  security_group_ids = [module.security_groups.db_sg_id]
  
  db_instance_class = var.db_instance_class
  db_name = var.db_name
  db_username = var.db_username
  db_password = var.db_password
}

# S3 Module
module "s3" {
  source = "../../modules/s3"
  
  environment = var.environment
  project_name = var.project_name
}

# Load Balancer Module
module "alb" {
  source = "../../modules/alb"
  
  environment = var.environment
  project_name = var.project_name
  
  vpc_id = module.vpc.vpc_id
  public_subnet_ids = module.vpc.public_subnet_ids
  security_group_ids = [module.security_groups.alb_sg_id]
  
  target_group_arns = [module.ec2.web_target_group_arn, module.ec2.app_target_group_arn]
}

# Outputs
output "vpc_id" {
  description = "ID of the VPC"
  value       = module.vpc.vpc_id
}

output "public_subnet_ids" {
  description = "IDs of the public subnets"
  value       = module.vpc.public_subnet_ids
}

output "private_subnet_ids" {
  description = "IDs of the private subnets"
  value       = module.vpc.private_subnet_ids
}

output "web_server_public_ips" {
  description = "Public IP addresses of web servers"
  value       = module.ec2.web_server_public_ips
}

output "app_server_private_ips" {
  description = "Private IP addresses of app servers"
  value       = module.ec2.app_server_private_ips
}

output "rds_endpoint" {
  description = "RDS instance endpoint"
  value       = module.rds.rds_endpoint
  sensitive   = true
}

output "alb_dns_name" {
  description = "DNS name of the Application Load Balancer"
  value       = module.alb.alb_dns_name
}

output "s3_bucket_name" {
  description = "Name of the S3 bucket"
  value       = module.s3.bucket_name
}
