# GuardDuty Configuration for Threat Detection
resource "aws_guardduty_detector" "main" {
  enable = true

  datasources {
    s3_logs {
      enable = true
    }
    kubernetes {
      audit_logs {
        enable = true
      }
    }
    malware_protection {
      scan_ec2_instance_with_findings {
        ebs_volumes {
          enable = true
        }
      }
    }
  }

  tags = {
    Name        = "${var.environment}-${var.project_name}-guardduty"
    Environment = var.environment
  }
}

# GuardDuty S3 Protection
resource "aws_guardduty_detector_feature" "s3_protection" {
  detector_id = aws_guardduty_detector.main.id
  name        = "S3_DATA_EVENTS"
  status      = "ENABLED"
}

# GuardDuty Malware Protection
resource "aws_guardduty_detector_feature" "malware_protection" {
  detector_id = aws_guardduty_detector.main.id
  name        = "MALWARE_PROTECTION"
  status      = "ENABLED"
}

# GuardDuty EKS Protection
resource "aws_guardduty_detector_feature" "eks_protection" {
  detector_id = aws_guardduty_detector.main.id
  name        = "EKS_AUDIT_LOGS"
  status      = "ENABLED"
}

# GuardDuty Publishing Destination
resource "aws_guardduty_publishing_destination" "main" {
  detector_id     = aws_guardduty_detector.main.id
  destination_arn = "arn:aws:s3:::${var.guardduty_bucket_name}"
  kms_key_arn     = aws_kms_key.guardduty.arn

  depends_on = [aws_s3_bucket_policy.guardduty]
}

# KMS Key for GuardDuty
resource "aws_kms_key" "guardduty" {
  description             = "KMS key for GuardDuty findings"
  deletion_window_in_days = 7

  tags = {
    Name        = "${var.environment}-${var.project_name}-guardduty-kms"
    Environment = var.environment
  }
}

# KMS Key Alias
resource "aws_kms_alias" "guardduty" {
  name          = "alias/${var.environment}-${var.project_name}-guardduty"
  target_key_id = aws_kms_key.guardduty.key_id
}

# S3 Bucket for GuardDuty Findings
resource "aws_s3_bucket" "guardduty" {
  bucket = var.guardduty_bucket_name

  tags = {
    Name        = "${var.environment}-${var.project_name}-guardduty-findings"
    Environment = var.environment
  }
}

# S3 Bucket Versioning
resource "aws_s3_bucket_versioning" "guardduty" {
  bucket = aws_s3_bucket.guardduty.id
  versioning_configuration {
    status = "Enabled"
  }
}

# S3 Bucket Encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "guardduty" {
  bucket = aws_s3_bucket.guardduty.id

  rule {
    apply_server_side_encryption_by_default {
      kms_master_key_id = aws_kms_key.guardduty.arn
      sse_algorithm     = "aws:kms"
    }
  }
}

# S3 Bucket Policy for GuardDuty
resource "aws_s3_bucket_policy" "guardduty" {
  bucket = aws_s3_bucket.guardduty.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "AWSGuardDutyBucketPermissions"
        Effect = "Allow"
        Principal = {
          Service = "guardduty.amazonaws.com"
        }
        Action   = "s3:PutObject"
        Resource = "${aws_s3_bucket.guardduty.arn}/*"
      },
      {
        Sid    = "AWSGuardDutyBucketPermissions2"
        Effect = "Allow"
        Principal = {
          Service = "guardduty.amazonaws.com"
        }
        Action   = "s3:GetBucketLocation"
        Resource = aws_s3_bucket.guardduty.arn
      }
    ]
  })
}

# GuardDuty Threat Intel Set
resource "aws_guardduty_threatintelset" "main" {
  name        = "${var.environment}-${var.project_name}-threat-intel"
  detector_id = aws_guardduty_detector.main.id
  format      = "TXT"
  location    = "https://s3.amazonaws.com/guardduty-threat-intel-sets/ThreatIntelSet.txt"
  activate    = true
}

# GuardDuty IP Set
resource "aws_guardduty_ipset" "main" {
  name        = "${var.environment}-${var.project_name}-ip-set"
  detector_id = aws_guardduty_detector.main.id
  format      = "TXT"
  location    = "https://s3.amazonaws.com/guardduty-threat-intel-sets/IPSet.txt"
  activate    = true
}
