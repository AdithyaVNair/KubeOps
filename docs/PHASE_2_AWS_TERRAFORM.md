# Phase 2 – AWS Integration & Terraform Automation

## Cost Protection & Free-Tier Checklist
- **No EKS, NAT Gateways, or Load Balancers** are created.
- **Single EC2 Ubuntu 22.04 LTS** instance in the default VPC.
- Permitted instance types: `t2.micro`, `t3.micro`, `t3.small` (2 GB RAM recommended for K3s).
- Root EBS volume is capped at **10–30 GB GP3** with `delete_on_termination = true`.
- Verify your AWS account's Free Tier / Free Plan eligibility in the AWS Billing Console before running `terraform apply`.

## Local Prerequisites
1. Install **Terraform CLI** (`>= 1.5.0`) locally and ensure `terraform` is on your `PATH`.
2. Configure AWS credentials locally via AWS CLI (`aws configure`) or `.env` (`AWS_PROFILE` / `AWS_ACCESS_KEY_ID` + `AWS_SECRET_ACCESS_KEY`) — **never commit credentials**.
3. Create an EC2 KeyPair in AWS (`us-east-1`) and download the `.pem` key outside the repository.

## Running Manually (Local CLI)
```bash
cd infrastructure/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your public IP (/32) and existing_key_name
terraform init
terraform plan
terraform apply
```

## Cleanup Instructions (Mandatory After Testing)
To avoid ongoing EC2 compute charges:
- **Temporary pause:** Stop the EC2 instance in AWS Console or CLI (`aws ec2 stop-instances --instance-ids <id>`).
- **Full teardown:** Run `terraform destroy` (or use the **Destroy** button in the KubeOps Terraform page with confirmation).
