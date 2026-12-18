# Fetch latest official Canonical Ubuntu 22.04 LTS AMI
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# Use Default VPC to avoid NAT Gateway and extra networking costs
data "aws_vpc" "default" {
  default = true
}

resource "aws_key_pair" "kubeops" {
  count      = var.existing_key_name == "" && var.ssh_public_key != "" ? 1 : 0
  key_name   = "kubeops-${var.environment}-key"
  public_key = var.ssh_public_key

  tags = {
    ManagedBy   = "KubeOps"
    Environment = var.environment
  }
}

resource "aws_security_group" "kubeops_node_sg" {
  name        = "kubeops-${var.environment}-node-sg"
  description = "Restricted Security Group for KubeOps single-node K3s/Docker/Nagios host"
  vpc_id      = data.aws_vpc.default.id

  # SSH restricted to operator IP
  ingress {
    description = "SSH from operator IP"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.allowed_ssh_cidr]
  }

  # HTTP / HTTPS for deployed web workloads
  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # K3s API restricted to control plane IP
  ingress {
    description = "K3s Kubernetes API"
    from_port   = 6443
    to_port     = 6443
    protocol    = "tcp"
    cidr_blocks = [var.allowed_control_plane_cidr]
  }

  # Nagios NRPE restricted to monitoring/control plane IP
  ingress {
    description = "Nagios NRPE"
    from_port   = 5666
    to_port     = 5666
    protocol    = "tcp"
    cidr_blocks = [var.allowed_control_plane_cidr]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name        = "kubeops-${var.environment}-node-sg"
    ManagedBy   = "KubeOps"
    Environment = var.environment
  }
}

resource "aws_instance" "kubeops_node" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  key_name                    = var.existing_key_name != "" ? var.existing_key_name : (length(aws_key_pair.kubeops) > 0 ? aws_key_pair.kubeops[0].key_name : null)
  vpc_security_group_ids      = [aws_security_group.kubeops_node_sg.id]
  associate_public_ip_address = true

  root_block_device {
    volume_type           = "gp3"
    volume_size           = var.root_volume_size_gb
    delete_on_termination = true
    encrypted             = true
  }

  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "required" # Enforce IMDSv2
  }

  tags = {
    Name        = var.instance_name
    ManagedBy   = "KubeOps"
    Environment = var.environment
    Role        = "k3s-single-node"
  }
}
