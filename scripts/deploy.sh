#!/bin/bash

# IaC Project Deployment Script
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
ENVIRONMENT=${1:-dev}
PROJECT_NAME="iac-project"
TERRAFORM_DIR="terraform/environments/$ENVIRONMENT"
ANSIBLE_DIR="ansible"

# Functions
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
    exit 1
}

check_requirements() {
    log "Checking requirements..."
    
    # Check if required tools are installed
    command -v terraform >/dev/null 2>&1 || error "Terraform is not installed"
    command -v ansible >/dev/null 2>&1 || error "Ansible is not installed"
    command -v aws >/dev/null 2>&1 || error "AWS CLI is not installed"
    
    # Check AWS credentials
    aws sts get-caller-identity >/dev/null 2>&1 || error "AWS credentials not configured"
    
    log "All requirements satisfied"
}

deploy_infrastructure() {
    log "Deploying infrastructure with Terraform..."
    
    cd $TERRAFORM_DIR
    
    # Initialize Terraform
    log "Initializing Terraform..."
    terraform init
    
    # Plan deployment
    log "Planning Terraform deployment..."
    terraform plan -out=tfplan
    
    # Apply deployment
    log "Applying Terraform deployment..."
    terraform apply tfplan
    
    # Get outputs
    log "Getting Terraform outputs..."
    terraform output -json > outputs.json
    
    cd - > /dev/null
}

configure_servers() {
    log "Configuring servers with Ansible..."
    
    cd $ANSIBLE_DIR
    
    # Generate inventory from Terraform outputs
    log "Generating Ansible inventory..."
    python3 scripts/generate_inventory.py ../$TERRAFORM_DIR/outputs.json
    
    # Run Ansible playbooks
    log "Running Ansible setup playbook..."
    ansible-playbook -i inventory/hosts.yml playbooks/setup.yml --become
    
    log "Running Ansible deployment playbook..."
    ansible-playbook -i inventory/hosts.yml playbooks/deploy.yml --become
    
    cd - > /dev/null
}

cleanup() {
    log "Cleaning up temporary files..."
    rm -f $TERRAFORM_DIR/tfplan
    rm -f $TERRAFORM_DIR/outputs.json
}

main() {
    log "Starting IaC Project deployment for environment: $ENVIRONMENT"
    
    check_requirements
    deploy_infrastructure
    configure_servers
    cleanup
    
    log "Deployment completed successfully!"
    log "You can access your application at the ALB DNS name shown in Terraform outputs"
}

# Handle script interruption
trap cleanup EXIT

# Run main function
main "$@"
