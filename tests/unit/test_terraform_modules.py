"""
Unit tests for Terraform modules
"""

import pytest
import json
import os
from pathlib import Path


class TestTerraformModules:
    """Test Terraform module configurations"""
    
    def test_vpc_module_structure(self):
        """Test VPC module structure"""
        vpc_path = Path("terraform/modules/vpc")
        assert vpc_path.exists(), "VPC module directory not found"
        
        required_files = ["main.tf", "variables.tf", "outputs.tf"]
        for file in required_files:
            assert (vpc_path / file).exists(), f"Required file {file} not found in VPC module"
    
    def test_security_groups_module_structure(self):
        """Test Security Groups module structure"""
        sg_path = Path("terraform/modules/security-groups")
        assert sg_path.exists(), "Security Groups module directory not found"
        
        required_files = ["main.tf", "variables.tf", "outputs.tf"]
        for file in required_files:
            assert (sg_path / file).exists(), f"Required file {file} not found in Security Groups module"
    
    def test_ec2_module_structure(self):
        """Test EC2 module structure"""
        ec2_path = Path("terraform/modules/ec2")
        assert ec2_path.exists(), "EC2 module directory not found"
        
        required_files = ["main.tf", "variables.tf", "outputs.tf"]
        for file in required_files:
            assert (ec2_path / file).exists(), f"Required file {file} not found in EC2 module"
        
        # Check user data scripts
        user_data_path = ec2_path / "user_data"
        assert user_data_path.exists(), "User data directory not found"
        assert (user_data_path / "web.sh").exists(), "Web user data script not found"
        assert (user_data_path / "app.sh").exists(), "App user data script not found"
    
    def test_rds_module_structure(self):
        """Test RDS module structure"""
        rds_path = Path("terraform/modules/rds")
        assert rds_path.exists(), "RDS module directory not found"
        
        required_files = ["main.tf", "variables.tf", "outputs.tf"]
        for file in required_files:
            assert (rds_path / file).exists(), f"Required file {file} not found in RDS module"
    
    def test_s3_module_structure(self):
        """Test S3 module structure"""
        s3_path = Path("terraform/modules/s3")
        assert s3_path.exists(), "S3 module directory not found"
        
        required_files = ["main.tf", "variables.tf", "outputs.tf"]
        for file in required_files:
            assert (s3_path / file).exists(), f"Required file {file} not found in S3 module"
    
    def test_alb_module_structure(self):
        """Test ALB module structure"""
        alb_path = Path("terraform/modules/alb")
        assert alb_path.exists(), "ALB module directory not found"
        
        required_files = ["main.tf", "variables.tf", "outputs.tf"]
        for file in required_files:
            assert (alb_path / file).exists(), f"Required file {file} not found in ALB module"
    
    def test_environment_configuration(self):
        """Test environment configuration structure"""
        dev_path = Path("terraform/environments/dev")
        assert dev_path.exists(), "Dev environment directory not found"
        
        required_files = ["main.tf", "variables.tf", "terraform.tfvars.example"]
        for file in required_files:
            assert (dev_path / file).exists(), f"Required file {file} not found in dev environment"
    
    def test_terraform_files_syntax(self):
        """Test Terraform files for basic syntax"""
        terraform_files = []
        
        # Find all .tf files
        for root, dirs, files in os.walk("terraform"):
            for file in files:
                if file.endswith(".tf"):
                    terraform_files.append(os.path.join(root, file))
        
        assert len(terraform_files) > 0, "No Terraform files found"
        
        # Basic syntax checks
        for tf_file in terraform_files:
            with open(tf_file, 'r') as f:
                content = f.read()
                
                # Check for basic Terraform syntax
                assert 'resource' in content or 'variable' in content or 'output' in content or 'module' in content, f"File {tf_file} doesn't contain valid Terraform syntax"
                
                # Check for balanced braces
                assert content.count('{') == content.count('}'), f"Unbalanced braces in {tf_file}"
                
                # Check for balanced parentheses
                assert content.count('(') == content.count(')'), f"Unbalanced parentheses in {tf_file}"
    
    def test_variables_consistency(self):
        """Test that variables are consistently defined"""
        # Check main.tf references variables that are defined
        main_tf_path = Path("terraform/environments/dev/main.tf")
        variables_tf_path = Path("terraform/environments/dev/variables.tf")
        
        if main_tf_path.exists() and variables_tf_path.exists():
            with open(main_tf_path, 'r') as f:
                main_content = f.read()
            
            with open(variables_tf_path, 'r') as f:
                variables_content = f.read()
            
            # Extract variable references from main.tf
            import re
            var_refs = re.findall(r'var\.(\w+)', main_content)
            
            # Extract variable definitions from variables.tf
            var_defs = re.findall(r'variable\s+"(\w+)"', variables_content)
            
            # Check that all referenced variables are defined
            for var_ref in set(var_refs):
                assert var_ref in var_defs, f"Variable {var_ref} is referenced but not defined"
    
    def test_outputs_consistency(self):
        """Test that outputs are consistently defined"""
        # Check that modules have outputs
        modules = ["vpc", "security-groups", "ec2", "rds", "s3", "alb"]
        
        for module in modules:
            module_path = Path(f"terraform/modules/{module}")
            outputs_file = module_path / "outputs.tf"
            
            if outputs_file.exists():
                with open(outputs_file, 'r') as f:
                    content = f.read()
                
                # Check for output blocks
                assert 'output' in content, f"Module {module} has no outputs defined"
                
                # Check for description and value in outputs
                output_blocks = content.split('output')[1:]  # Skip first empty split
                for output_block in output_blocks:
                    assert 'description' in output_block, f"Module {module} has output without description"
                    assert 'value' in output_block, f"Module {module} has output without value"


class TestAnsibleStructure:
    """Test Ansible configuration structure"""
    
    def test_ansible_directory_structure(self):
        """Test Ansible directory structure"""
        ansible_path = Path("ansible")
        assert ansible_path.exists(), "Ansible directory not found"
        
        required_dirs = ["playbooks", "roles", "inventory", "scripts"]
        for dir_name in required_dirs:
            assert (ansible_path / dir_name).exists(), f"Required directory {dir_name} not found"
    
    def test_playbooks_exist(self):
        """Test that playbooks exist"""
        playbooks_path = Path("ansible/playbooks")
        required_playbooks = ["setup.yml", "deploy.yml"]
        
        for playbook in required_playbooks:
            assert (playbooks_path / playbook).exists(), f"Required playbook {playbook} not found"
    
    def test_roles_structure(self):
        """Test Ansible roles structure"""
        roles_path = Path("ansible/roles")
        required_roles = ["common", "nginx", "docker", "python_app", "monitoring", "prometheus", "grafana"]
        
        for role in required_roles:
            role_path = roles_path / role
            assert role_path.exists(), f"Required role {role} not found"
            
            # Check for tasks directory
            assert (role_path / "tasks").exists(), f"Role {role} missing tasks directory"
            assert (role_path / "tasks" / "main.yml").exists(), f"Role {role} missing main.yml in tasks"
    
    def test_inventory_structure(self):
        """Test inventory structure"""
        inventory_path = Path("ansible/inventory")
        assert (inventory_path / "hosts.yml").exists(), "Inventory file not found"
    
    def test_scripts_exist(self):
        """Test that scripts exist"""
        scripts_path = Path("ansible/scripts")
        assert (scripts_path / "generate_inventory.py").exists(), "Inventory generation script not found"


if __name__ == '__main__':
    pytest.main([__file__])
