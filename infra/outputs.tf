output "lab_instance_id" {
  value       = aws_instance.lab.id
  sensitive   = true
  description = "Runtime-only binding; do not publish."
}

output "lab_security_group_id" {
  value       = aws_security_group.lab.id
  sensitive   = true
  description = "Runtime-only cleanup binding; do not publish."
}
