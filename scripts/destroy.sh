#!/bin/bash

# IaC Project Destruction Script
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

confirm_destruction() {
    warn "This will destroy all resources in the $ENVIRONMENT environment!"
    warn "This action cannot be undone!"
    echo
    read -p "Are you sure you want to continue? (yes/no): " -r
    echo
    if [[ ! $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
        log "Destruction cancelled"
        exit 0
    fi
}

destroy_infrastructure() {
    log "Destroying infrastructure with Terraform..."
    
    cd $TERRAFORM_DIR
    
    # Initialize Terraform if needed
    if [ ! -d ".terraform" ]; then
        log "Initializing Terraform..."
        terraform init
    fi
    
    # Plan destruction
    log "Planning Terraform destruction..."
    terraform plan -destroy -out=destroy.tfplan
    
    # Apply destruction
    log "Applying Terraform destruction..."
    terraform apply destroy.tfplan
    
    cd - > /dev/null
}

cleanup() {
    log "Cleaning up temporary files..."
    rm -f $TERRAFORM_DIR/destroy.tfplan
    rm -f $TERRAFORM_DIR/outputs.json
}

main() {
    log "Starting IaC Project destruction for environment: $ENVIRONMENT"
    
    confirm_destruction
    destroy_infrastructure
    cleanup
    
    log "Destruction completed successfully!"
}

# Handle script interruption
trap cleanup EXIT

# Run main function
main "$@"
