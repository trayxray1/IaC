# IaC Project Makefile

.PHONY: help install deploy destroy test lint clean

# Default target
help:
	@echo "IaC Project - Infrastructure as Code"
	@echo ""
	@echo "Available targets:"
	@echo "  install     - Install dependencies"
	@echo "  deploy      - Deploy infrastructure"
	@echo "  destroy     - Destroy infrastructure"
	@echo "  test        - Run tests"
	@echo "  lint        - Run linting"
	@echo "  clean       - Clean temporary files"
	@echo "  help        - Show this help"

# Install dependencies
install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt
	@echo "Dependencies installed successfully!"

# Deploy infrastructure
deploy:
	@echo "Deploying infrastructure..."
	chmod +x scripts/deploy.sh
	./scripts/deploy.sh dev

# Destroy infrastructure
destroy:
	@echo "Destroying infrastructure..."
	chmod +x scripts/destroy.sh
	./scripts/destroy.sh dev

# Run tests
test:
	@echo "Running tests..."
	python -m pytest tests/ -v --cov=.

# Run linting
lint:
	@echo "Running Terraform linting..."
	cd terraform && terraform fmt -check -recursive
	@echo "Running Ansible linting..."
	ansible-lint ansible/playbooks/
	@echo "Running Python linting..."
	python -m flake8 tests/ ansible/scripts/

# Clean temporary files
clean:
	@echo "Cleaning temporary files..."
	find . -type f -name "*.tfstate*" -delete
	find . -type f -name "*.tfplan*" -delete
	find . -type d -name ".terraform" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.retry" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "Cleanup completed!"

# Format code
format:
	@echo "Formatting Terraform code..."
	cd terraform && terraform fmt -recursive
	@echo "Formatting Python code..."
	python -m black tests/ ansible/scripts/

# Validate Terraform
validate:
	@echo "Validating Terraform configuration..."
	cd terraform/environments/dev && terraform init
	cd terraform/environments/dev && terraform validate
	@echo "Terraform validation completed!"

# Plan Terraform
plan:
	@echo "Planning Terraform deployment..."
	cd terraform/environments/dev && terraform init
	cd terraform/environments/dev && terraform plan

# Apply Terraform
apply:
	@echo "Applying Terraform configuration..."
	cd terraform/environments/dev && terraform init
	cd terraform/environments/dev && terraform apply

# Run Ansible
ansible-setup:
	@echo "Running Ansible setup..."
	cd ansible && ansible-playbook -i inventory/hosts.yml playbooks/setup.yml --become

ansible-deploy:
	@echo "Running Ansible deployment..."
	cd ansible && ansible-playbook -i inventory/hosts.yml playbooks/deploy.yml --become

# Security scan
security-scan:
	@echo "Running security scan..."
	trivy fs .
	checkov -d terraform/ --framework terraform

# Generate documentation
docs:
	@echo "Generating documentation..."
	@echo "Documentation is available in README.md"

# Show status
status:
	@echo "Infrastructure status:"
	@cd terraform/environments/dev && terraform output 2>/dev/null || echo "No infrastructure deployed"
	@echo ""
	@echo "Ansible inventory:"
	@cd ansible && ansible-inventory -i inventory/hosts.yml --list 2>/dev/null || echo "No inventory available"
