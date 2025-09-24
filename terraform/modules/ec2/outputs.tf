# EC2 Module Outputs

output "web_server_public_ips" {
  description = "Public IP addresses of web servers"
  value       = data.aws_instances.web.public_ips
}

output "app_server_private_ips" {
  description = "Private IP addresses of app servers"
  value       = data.aws_instances.app.private_ips
}

output "target_group_arn" {
  description = "ARN of the web target group"
  value       = aws_lb_target_group.web.arn
}

output "app_target_group_arn" {
  description = "ARN of the app target group"
  value       = aws_lb_target_group.app.arn
}

# Data sources to get instance information
data "aws_instances" "web" {
  filter {
    name   = "tag:Name"
    values = ["${var.environment}-web-server"]
  }
  depends_on = [aws_autoscaling_group.web]
}

data "aws_instances" "app" {
  filter {
    name   = "tag:Name"
    values = ["${var.environment}-app-server"]
  }
  depends_on = [aws_autoscaling_group.app]
}
