output "instance_id" {
  description = "Provisioned EC2 Instance ID"
  value       = aws_instance.kubeops_node.id
}

output "public_ip" {
  description = "Public IPv4 address of the EC2 instance"
  value       = aws_instance.kubeops_node.public_ip
}

output "private_ip" {
  description = "Private IPv4 address of the EC2 instance"
  value       = aws_instance.kubeops_node.private_ip
}

output "availability_zone" {
  description = "Availability Zone of the EC2 instance"
  value       = aws_instance.kubeops_node.availability_zone
}

output "security_group_id" {
  description = "Attached Security Group ID"
  value       = aws_security_group.kubeops_node_sg.id
}
