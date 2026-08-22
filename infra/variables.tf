variable "aws_profile" {
  type        = string
  description = "Personal AWS CLI profile for this POC."
  default     = "amit"
}

variable "aws_region" {
  type        = string
  description = "AWS Region for the disposable lab."
  default     = "ap-southeast-1"
}

variable "expected_account_id" {
  type        = string
  description = "Runtime-only account guard supplied by the preflight script."
  sensitive   = true
}

variable "subnet_id" {
  type        = string
  description = "An explicitly approved existing VPC subnet validated by preflight."
  sensitive   = true
}

variable "lab_ami_id" {
  type        = string
  description = "Runtime-only AMI selected by the preflight script."
  sensitive   = true
  default     = null
}

variable "ttl" {
  type        = string
  description = "Required cleanup date in DD-MM-YY format."

  validation {
    condition     = can(regex("^[0-9]{2}-[0-9]{2}-[0-9]{2}$", var.ttl))
    error_message = "ttl must use DD-MM-YY format."
  }
}

variable "created_on" {
  type        = string
  description = "UTC creation date supplied by the preflight script."

  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", var.created_on))
    error_message = "created_on must use YYYY-MM-DD format."
  }
}

variable "poc_version" {
  type        = string
  description = "Human-readable POC revision."
  default     = "v0.2"
}
