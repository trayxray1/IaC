#!/usr/bin/env python3
"""
Generate Ansible inventory from Terraform outputs
"""

import json
import sys
import os
from pathlib import Path

def load_terraform_outputs(outputs_file):
    """Load Terraform outputs from JSON file"""
    try:
        with open(outputs_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Terraform outputs file not found: {outputs_file}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in outputs file: {e}")
        sys.exit(1)

def generate_inventory(outputs):
    """Generate Ansible inventory from Terraform outputs"""
    inventory = {
        'all': {
            'children': {
                'web_servers': {
                    'hosts': {},
                    'vars': {
                        'ansible_user': 'ec2-user',
                        'ansible_ssh_private_key_file': '~/.ssh/iac-key.pem',
                        'server_type': 'web'
                    }
                },
                'app_servers': {
                    'hosts': {},
                    'vars': {
                        'ansible_user': 'ec2-user',
                        'ansible_ssh_private_key_file': '~/.ssh/iac-key.pem',
                        'server_type': 'app'
                    }
                },
                'database_servers': {
                    'hosts': {},
                    'vars': {
                        'ansible_user': 'ec2-user',
                        'ansible_ssh_private_key_file': '~/.ssh/iac-key.pem',
                        'server_type': 'database'
                    }
                },
                'monitoring_servers': {
                    'hosts': {},
                    'vars': {
                        'ansible_user': 'ec2-user',
                        'ansible_ssh_private_key_file': '~/.ssh/iac-key.pem',
                        'server_type': 'monitoring'
                    }
                }
            },
            'vars': {
                'ansible_python_interpreter': '/usr/bin/python3',
                'ansible_ssh_common_args': '-o StrictHostKeyChecking=no',
                'environment': os.environ.get('ENVIRONMENT', 'dev')
            }
        }
    }
    
    # Add web servers
    web_ips = outputs.get('web_server_public_ips', {}).get('value', [])
    for i, ip in enumerate(web_ips, 1):
        inventory['all']['children']['web_servers']['hosts'][f'web-{i}'] = {
            'ansible_host': ip
        }
    
    # Add app servers
    app_ips = outputs.get('app_server_private_ips', {}).get('value', [])
    for i, ip in enumerate(app_ips, 1):
        inventory['all']['children']['app_servers']['hosts'][f'app-{i}'] = {
            'ansible_host': ip
        }
    
    # Add database server (if available)
    db_endpoint = outputs.get('rds_endpoint', {}).get('value', '')
    if db_endpoint:
        inventory['all']['children']['database_servers']['hosts']['db-1'] = {
            'ansible_host': db_endpoint.split(':')[0]  # Extract hostname from endpoint
        }
    
    # Add monitoring server (use first web server for now)
    if web_ips:
        inventory['all']['children']['monitoring_servers']['hosts']['monitoring-1'] = {
            'ansible_host': web_ips[0]
        }
    
    return inventory

def write_inventory(inventory, output_file):
    """Write inventory to YAML file"""
    import yaml
    
    # Ensure output directory exists
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        yaml.dump(inventory, f, default_flow_style=False, sort_keys=False)

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 generate_inventory.py <terraform_outputs.json>")
        sys.exit(1)
    
    outputs_file = sys.argv[1]
    inventory_file = 'inventory/hosts.yml'
    
    print(f"Loading Terraform outputs from: {outputs_file}")
    outputs = load_terraform_outputs(outputs_file)
    
    print("Generating Ansible inventory...")
    inventory = generate_inventory(outputs)
    
    print(f"Writing inventory to: {inventory_file}")
    write_inventory(inventory, inventory_file)
    
    print("Inventory generation completed successfully!")

if __name__ == '__main__':
    main()
