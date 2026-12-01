
variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  default     = "ap-south-1"
}

variable "instance_type" {
  description = "EC2 instance size for Jenkins and TaskFlow"
  type        = string
  default     = "t3.small"
}

variable "admin_cidr" {
  description = "Your public IP address in CIDR format, for example 203.0.113.10/32"
  type        = string

  validation {
    condition     = can(cidrhost(var.admin_cidr, 0)) && endswith(var.admin_cidr, "/32")
    error_message = "Provide your public IP address with /32, for example 203.0.113.10/32."
  }
}

variable "key_name" {
  description = "AWS SSH key pair name"
  type        = string
  default     = "taskflow-key"
}

variable "project_name" {
  description = "Name tag for infrastructure resources"
  type        = string
  default     = "TaskFlow"
}

variable "environment" {
  description = "Environment identifier"
  type        = string
  default     = "Production"
}
