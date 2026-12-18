variable "aws_region" {
  description = "AWS region for KubeOps infrastructure"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment label (e.g. dev, staging)"
  type        = string
  default     = "dev"
}

variable "instance_name" {
  description = "EC2 Name tag for the KubeOps node"
  type        = string
  default     = "kubeops-k3s-node-01"
}

variable "instance_type" {
  description = "Cost-protected EC2 instance type. t3.small (2GB RAM) recommended for K3s; t2.micro/t3.micro for minimal tests."
  type        = string
  default     = "t3.small"

  validation {
    condition     = contains(["t2.micro", "t3.micro", "t3.small"], var.instance_type)
    error_message = "Cost protection: Only t2.micro, t3.micro, or t3.small are permitted by KubeOps."
  }
}

variable "root_volume_size_gb" {
  description = "GP3 root EBS volume size in GB (capped at 30 GB for Free Tier / cost safety)"
  type        = number
  default     = 20

  validation {
    condition     = var.root_volume_size_gb >= 10 && var.root_volume_size_gb <= 30
    error_message = "Cost protection: root_volume_size_gb must be between 10 and 30 GB."
  }
}

variable "allowed_ssh_cidr" {
  description = "Your public IP in CIDR notation (e.g. 203.0.113.10/32) for SSH access. Never use 0.0.0.0/0."
  type        = string

  validation {
    condition     = var.allowed_ssh_cidr != "0.0.0.0/0" && can(cidrhost(var.allowed_ssh_cidr, 0))
    error_message = "Security requirement: allowed_ssh_cidr must be a valid CIDR and cannot be 0.0.0.0/0."
  }
}

variable "allowed_control_plane_cidr" {
  description = "CIDR allowed to reach K3s API (6443) and Nagios NRPE (5666)"
  type        = string

  validation {
    condition     = var.allowed_control_plane_cidr != "0.0.0.0/0" && can(cidrhost(var.allowed_control_plane_cidr, 0))
    error_message = "Security requirement: allowed_control_plane_cidr must be a valid CIDR and cannot be 0.0.0.0/0."
  }
}

variable "existing_key_name" {
  description = "Optional name of an existing AWS EC2 KeyPair. Leave empty if providing ssh_public_key."
  type        = string
  default     = ""
}

variable "ssh_public_key" {
  description = "SSH public key material (never private key) if creating a new AWS KeyPair."
  type        = string
  default     = ""
}
