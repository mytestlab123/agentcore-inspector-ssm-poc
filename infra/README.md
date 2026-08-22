# Disposable lab infrastructure

This Terraform root creates exactly one short-lived EC2 lab target, one
security group, and the EC2 SSM role and instance profile. It does not create
a VPC, subnet, route, Internet Gateway, NAT Gateway, Elastic IP, VPC endpoint,
load balancer, bucket, database, queue, ECR repository, or AgentCore runtime.

The public IPv4 address is explicitly approved for this default-VPC POC because
the target otherwise cannot reach SSM or Inspector without new paid network
infrastructure. It has no inbound rules, no SSH key, IMDSv2 required, and only
DNS plus HTTPS egress. The address is released when the instance is destroyed.

`scripts/lab.sh` is the only supported lifecycle entry point. It verifies the
personal account, zero pre-existing EC2 targets, existing Inspector EC2
coverage, and a usable default subnet before generating ignored local inputs.
It then plans, applies, or destroys this exact root. Local state is a deliberate
exception for a one-day personal lab: remote state would create additional S3
and DynamoDB resources outside the approved footprint. Owner: Amit. Expiry:
the mandatory `TTL` tag.
