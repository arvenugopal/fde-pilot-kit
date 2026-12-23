output "service_url" {
  value = "https://${aws_apprunner_service.this.service_url}"
}

output "ecr_repository_url" {
  value = aws_ecr_repository.this.repository_url
}
