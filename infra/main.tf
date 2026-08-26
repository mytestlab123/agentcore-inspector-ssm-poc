data "aws_caller_identity" "current" {}

data "aws_subnet" "lab" {
  id = var.subnet_id
}

data "aws_vpc" "lab" {
  id = data.aws_subnet.lab.vpc_id
}

data "aws_ssm_parameter" "al2023" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

locals {
  project    = "agentcore-inspector-ssm-poc"
  lab_ami_id = coalesce(var.lab_ami_id, data.aws_ssm_parameter.al2023.value)
  tags = {
    Name                   = "agentcore-inspector-ssm-lab-v02"
    Project                = local.project
    Environment            = "lab"
    dev                    = "amit"
    project                = local.project
    created                = var.created_on
    tools                  = "cdx"
    environment            = "dev"
    owner                  = "amit"
    version                = var.poc_version
    TTL                    = var.ttl
    purpose                = "inspector-ssm-agentcore-poc"
    phase                  = "live-lab"
    PublicExposureApproved = "yes-no-ingress-https-egress-only"
  }

  # IAM treats tag keys as case-insensitive. EC2 keeps the capitalized aliases
  # needed by the runtime scope check, while IAM receives the required lowercase
  # tag keys only.
  iam_tags = {
    for key, value in local.tags : key => value
    if key != "Project" && key != "Environment"
  }
}

resource "aws_iam_role" "ec2_ssm" {
  name = "agentcore-inspector-ssm-lab-ec2-v02"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })

  tags = local.iam_tags
}

resource "aws_iam_role_policy" "ec2_ssm_core" {
  name = "agentcore-inspector-ssm-lab-ec2-v02"
  role = aws_iam_role.ec2_ssm.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "SsmCore"
        Effect = "Allow"
        Action = [
          "ssm:DescribeAssociation",
          "ssm:GetDeployablePatchSnapshotForInstance",
          "ssm:GetDocument",
          "ssm:GetManifest",
          "ssm:GetParameter",
          "ssm:GetParameters",
          "ssm:ListAssociations",
          "ssm:PutComplianceItems",
          "ssm:PutConfigurePackageResult",
          "ssm:PutInventory",
          "ssm:UpdateAssociationStatus",
          "ssm:UpdateInstanceAssociationStatus",
          "ssm:UpdateInstanceInformation",
        ]
        Resource = "*"
      },
      {
        Sid    = "SsmMessageChannels"
        Effect = "Allow"
        Action = [
          "ssmmessages:CreateControlChannel",
          "ssmmessages:CreateDataChannel",
          "ssmmessages:OpenControlChannel",
          "ssmmessages:OpenDataChannel",
        ]
        Resource = "*"
      },
      {
        Sid    = "Ec2MessageChannels"
        Effect = "Allow"
        Action = [
          "ec2messages:AcknowledgeMessage",
          "ec2messages:DeleteMessage",
          "ec2messages:FailMessage",
          "ec2messages:GetEndpoint",
          "ec2messages:GetMessages",
          "ec2messages:SendReply",
        ]
        Resource = "*"
      },
    ]
  })
}

resource "aws_iam_instance_profile" "ec2_ssm" {
  name = "agentcore-inspector-ssm-lab-ec2-v02"
  role = aws_iam_role.ec2_ssm.name
  tags = local.iam_tags
}

resource "aws_security_group" "lab" {
  name        = "agentcore-inspector-ssm-lab-v02"
  description = "No inbound access; DNS and HTTPS egress only for the disposable POC."
  vpc_id      = data.aws_vpc.lab.id

  ingress = []

  egress {
    description = "HTTPS for SSM, Inspector, and operating-system repositories"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "VPC DNS over UDP"
    from_port   = 53
    to_port     = 53
    protocol    = "udp"
    cidr_blocks = [data.aws_vpc.lab.cidr_block]
  }

  egress {
    description = "VPC DNS over TCP"
    from_port   = 53
    to_port     = 53
    protocol    = "tcp"
    cidr_blocks = [data.aws_vpc.lab.cidr_block]
  }

  tags = local.tags
}

resource "aws_instance" "lab" {
  ami                         = local.lab_ami_id
  instance_type               = "t3.micro"
  subnet_id                   = data.aws_subnet.lab.id
  associate_public_ip_address = true
  iam_instance_profile        = aws_iam_instance_profile.ec2_ssm.name
  vpc_security_group_ids      = [aws_security_group.lab.id]

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    volume_type           = "gp3"
    volume_size           = 8
    encrypted             = true
    delete_on_termination = true
  }

  tags = local.tags

  lifecycle {
    precondition {
      condition     = data.aws_caller_identity.current.account_id == var.expected_account_id
      error_message = "The active identity did not match the account selected by preflight."
    }

    precondition {
      condition     = data.aws_subnet.lab.map_public_ip_on_launch
      error_message = "The selected subnet must support the explicitly approved public IPv4 design."
    }
  }
}
