
# EC2 public IP
output "ec2_public_ip" {
  description = "Public IP address of TaskFlow EC2 instance"
  value       = aws_instance.public_instance.public_ip
}

# TaskFlow application URL
output "task_manager_url" {
  description = "TaskFlow application URL"
  value       = "http://${aws_instance.public_instance.public_ip}:5000"
}

# Jenkins private local access URL
output "jenkins_url" {
  description = "Open Jenkins after establishing SSH tunnel"
  value       = "http://localhost:8080"
}

# SSH connection command
output "ssh_command" {
  description = "SSH connection to EC2"
  value       = "ssh -i .\\${var.key_name} ubuntu@${aws_instance.public_instance.public_ip}"
}

# Jenkins SSH tunnel command
output "jenkins_tunnel_command" {
  description = "Run this command to access Jenkins securely"
  value       = "ssh -i .\\${var.key_name} -L 8080:localhost:8080 ubuntu@${aws_instance.public_instance.public_ip}"
}
