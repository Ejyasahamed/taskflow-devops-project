# Output public IP of the EC2 instance (preserved from original config)
output "ec2_public_ip" {
  description = "Public IP address of the deployed EC2 instance"
  value       = aws_instance.public_instance.public_ip
}

# Direct application access URL
output "task_manager_url" {
  description = "Direct Web URL to access the Task Management Website"
  value       = "http://${aws_instance.public_instance.public_ip}:5000"
}

# Jenkins CI URL
output "jenkins_url" {
  description = "URL to access Jenkins CI dashboard"
  value       = "http://${aws_instance.public_instance.public_ip}:8080"
}

# Convenient SSH connect command
output "ssh_command" {
  description = "Command to connect to the EC2 instance via SSH"
  value       = "ssh -i ${var.key_name} ubuntu@${aws_instance.public_instance.public_ip}"
}
