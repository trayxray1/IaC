"""
Integration tests for IaC infrastructure
"""

import pytest
import boto3
import requests
import time
from typing import Dict, Any


class TestInfrastructure:
    """Test infrastructure components"""
    
    @pytest.fixture(scope="class")
    def aws_session(self):
        """Create AWS session"""
        return boto3.Session()
    
    @pytest.fixture(scope="class")
    def ec2_client(self, aws_session):
        """Create EC2 client"""
        return aws_session.client('ec2')
    
    @pytest.fixture(scope="class")
    def rds_client(self, aws_session):
        """Create RDS client"""
        return aws_session.client('rds')
    
    @pytest.fixture(scope="class")
    def s3_client(self, aws_session):
        """Create S3 client"""
        return aws_session.client('s3')
    
    @pytest.fixture(scope="class")
    def elbv2_client(self, aws_session):
        """Create ELBv2 client"""
        return aws_session.client('elbv2')
    
    def test_vpc_exists(self, ec2_client):
        """Test that VPC exists"""
        response = ec2_client.describe_vpcs(
            Filters=[
                {'Name': 'tag:Name', 'Values': ['*iac-project*']},
                {'Name': 'state', 'Values': ['available']}
            ]
        )
        assert len(response['Vpcs']) > 0, "VPC not found"
    
    def test_subnets_exist(self, ec2_client):
        """Test that subnets exist"""
        response = ec2_client.describe_subnets(
            Filters=[
                {'Name': 'tag:Name', 'Values': ['*iac-project*']},
                {'Name': 'state', 'Values': ['available']}
            ]
        )
        assert len(response['Subnets']) >= 4, "Expected at least 4 subnets (2 public, 2 private)"
    
    def test_security_groups_exist(self, ec2_client):
        """Test that security groups exist"""
        response = ec2_client.describe_security_groups(
            Filters=[
                {'Name': 'tag:Name', 'Values': ['*iac-project*']}
            ]
        )
        assert len(response['SecurityGroups']) >= 3, "Expected at least 3 security groups"
    
    def test_ec2_instances_exist(self, ec2_client):
        """Test that EC2 instances exist"""
        response = ec2_client.describe_instances(
            Filters=[
                {'Name': 'tag:Name', 'Values': ['*iac-project*']},
                {'Name': 'instance-state-name', 'Values': ['running']}
            ]
        )
        instances = []
        for reservation in response['Reservations']:
            instances.extend(reservation['Instances'])
        assert len(instances) > 0, "No running EC2 instances found"
    
    def test_rds_instance_exists(self, rds_client):
        """Test that RDS instance exists"""
        response = rds_client.describe_db_instances(
            DBInstanceIdentifier='*iac-project*'
        )
        assert len(response['DBInstances']) > 0, "RDS instance not found"
    
    def test_s3_bucket_exists(self, s3_client):
        """Test that S3 bucket exists"""
        response = s3_client.list_buckets()
        bucket_names = [bucket['Name'] for bucket in response['Buckets']]
        iac_buckets = [name for name in bucket_names if 'iac-project' in name]
        assert len(iac_buckets) > 0, "S3 bucket not found"
    
    def test_load_balancer_exists(self, elbv2_client):
        """Test that load balancer exists"""
        response = elbv2_client.describe_load_balancers()
        lb_names = [lb['LoadBalancerName'] for lb in response['LoadBalancers']]
        iac_lbs = [name for name in lb_names if 'iac-project' in name]
        assert len(iac_lbs) > 0, "Load balancer not found"
    
    def test_web_application_health(self, elbv2_client):
        """Test web application health"""
        # Get load balancer DNS name
        response = elbv2_client.describe_load_balancers()
        lb_dns = None
        for lb in response['LoadBalancers']:
            if 'iac-project' in lb['LoadBalancerName']:
                lb_dns = lb['DNSName']
                break
        
        assert lb_dns is not None, "Load balancer DNS not found"
        
        # Test health endpoint
        try:
            response = requests.get(f"http://{lb_dns}/health", timeout=30)
            assert response.status_code == 200, f"Health check failed: {response.status_code}"
        except requests.RequestException as e:
            pytest.fail(f"Failed to connect to load balancer: {e}")
    
    def test_application_endpoints(self, elbv2_client):
        """Test application endpoints"""
        # Get load balancer DNS name
        response = elbv2_client.describe_load_balancers()
        lb_dns = None
        for lb in response['LoadBalancers']:
            if 'iac-project' in lb['LoadBalancerName']:
                lb_dns = lb['DNSName']
                break
        
        assert lb_dns is not None, "Load balancer DNS not found"
        
        # Test main endpoint
        try:
            response = requests.get(f"http://{lb_dns}/", timeout=30)
            assert response.status_code == 200, f"Main endpoint failed: {response.status_code}"
            assert 'IaC Project' in response.text, "Expected content not found"
        except requests.RequestException as e:
            pytest.fail(f"Failed to connect to main endpoint: {e}")
    
    def test_cloudwatch_logs_exist(self, aws_session):
        """Test that CloudWatch logs exist"""
        logs_client = aws_session.client('logs')
        response = logs_client.describe_log_groups(
            logGroupNamePrefix='/aws/ec2/'
        )
        iac_log_groups = [lg for lg in response['logGroups'] if 'iac' in lg['logGroupName'].lower()]
        assert len(iac_log_groups) > 0, "CloudWatch log groups not found"
    
    def test_cloudwatch_metrics_exist(self, aws_session):
        """Test that CloudWatch metrics exist"""
        cloudwatch_client = aws_session.client('cloudwatch')
        response = cloudwatch_client.list_metrics(
            Namespace='IaC'
        )
        assert len(response['Metrics']) > 0, "CloudWatch metrics not found"
    
    def test_guardduty_enabled(self, aws_session):
        """Test that GuardDuty is enabled"""
        guardduty_client = aws_session.client('guardduty')
        response = guardduty_client.list_detectors()
        assert len(response['DetectorIds']) > 0, "GuardDuty not enabled"
    
    def test_cloudtrail_enabled(self, aws_session):
        """Test that CloudTrail is enabled"""
        cloudtrail_client = aws_session.client('cloudtrail')
        response = cloudtrail_client.describe_trails()
        iac_trails = [trail for trail in response['trailList'] if 'iac-project' in trail['Name']]
        assert len(iac_trails) > 0, "CloudTrail not enabled"


class TestSecurity:
    """Test security configurations"""
    
    def test_encryption_at_rest(self, aws_session):
        """Test encryption at rest for RDS and S3"""
        rds_client = aws_session.client('rds')
        s3_client = aws_session.client('s3')
        
        # Test RDS encryption
        response = rds_client.describe_db_instances()
        for db in response['DBInstances']:
            if 'iac-project' in db['DBInstanceIdentifier']:
                assert db['StorageEncrypted'], f"RDS instance {db['DBInstanceIdentifier']} not encrypted"
        
        # Test S3 encryption
        response = s3_client.list_buckets()
        for bucket in response['Buckets']:
            if 'iac-project' in bucket['Name']:
                try:
                    encryption = s3_client.get_bucket_encryption(Bucket=bucket['Name'])
                    assert 'ServerSideEncryptionConfiguration' in encryption, f"S3 bucket {bucket['Name']} not encrypted"
                except s3_client.exceptions.NoSuchEncryptionConfiguration:
                    pytest.fail(f"S3 bucket {bucket['Name']} not encrypted")
    
    def test_public_access_blocked(self, aws_session):
        """Test that S3 buckets have public access blocked"""
        s3_client = aws_session.client('s3')
        response = s3_client.list_buckets()
        
        for bucket in response['Buckets']:
            if 'iac-project' in bucket['Name']:
                try:
                    pab = s3_client.get_public_access_block(Bucket=bucket['Name'])
                    config = pab['PublicAccessBlockConfiguration']
                    assert config['BlockPublicAcls'], f"S3 bucket {bucket['Name']} allows public ACLs"
                    assert config['BlockPublicPolicy'], f"S3 bucket {bucket['Name']} allows public policies"
                    assert config['IgnorePublicAcls'], f"S3 bucket {bucket['Name']} ignores public ACLs"
                    assert config['RestrictPublicBuckets'], f"S3 bucket {bucket['Name']} restricts public buckets"
                except s3_client.exceptions.NoSuchPublicAccessBlockConfiguration:
                    pytest.fail(f"S3 bucket {bucket['Name']} has no public access block configuration")
    
    def test_security_groups_restrictive(self, aws_session):
        """Test that security groups are restrictive"""
        ec2_client = aws_session.client('ec2')
        response = ec2_client.describe_security_groups(
            Filters=[
                {'Name': 'tag:Name', 'Values': ['*iac-project*']}
            ]
        )
        
        for sg in response['SecurityGroups']:
            for rule in sg['IpPermissions']:
                # Check for overly permissive rules
                for ip_range in rule.get('IpRanges', []):
                    if ip_range.get('CidrIp') == '0.0.0.0/0':
                        # Only allow HTTP/HTTPS from anywhere
                        if rule.get('FromPort') not in [80, 443]:
                            pytest.fail(f"Security group {sg['GroupName']} allows unrestricted access on port {rule.get('FromPort')}")


if __name__ == '__main__':
    pytest.main([__file__])
