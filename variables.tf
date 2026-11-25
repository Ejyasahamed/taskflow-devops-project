variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  default     = "ap-south-1"
}

variable "aws_access_key" {
  description = "AWS Access Key ID (leave empty to use environment variable or ~/.aws/credentials)"
  type        = string
  default     = ""
  sensitive   = true
}

variable "aws_secret_key" {
  description = "AWS Secret Access Key (leave empty to use environment variable or ~/.aws/credentials)"
  type        = string
  default     = ""
  sensitive   = true
}

variable "instance_type" {
  description = "EC2 instance size"
  type        = string
  default     = "t3.micro"
}

variable "ami_id" {
  description = "Ubuntu AMI ID for ap-south-1 (Mumbai)"
  type        = string
  # Ubuntu 22.04 LTS AMI in ap-south-1
  default = "ami-0d54604676873b4ec"
}

variable "key_name" {
  description = "Name of the SSH key pair"
  type        = string
  default     = "mywebserver-01.pem"
}

variable "project_name" {
  description = "Name tag for infrastructure resources"
  type        = string
  default     = "TechNova-TaskManager"
}

variable "environment" {
  description = "Environment identifier"
  type        = string
  default     = "Production"
}
