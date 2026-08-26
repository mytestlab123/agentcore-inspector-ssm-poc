terraform {
  # Personal, disposable POC: local state is intentional. A remote backend
  # would add S3/DynamoDB resources that are outside the approved footprint.
  required_version = ">= 1.15.0, < 2.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  profile             = var.aws_profile
  region              = var.aws_region
  allowed_account_ids = [var.expected_account_id]
}
