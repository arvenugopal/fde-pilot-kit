output "vpc_endpoint_id" {
  description = "Use this ID in aws:SourceVpce conditions."
  value       = aws_vpc_endpoint.bedrock_runtime.id
}

output "app_role_arn" {
  description = "Give this role to the ECS task that runs the app."
  value       = aws_iam_role.app.arn
}

output "model_arn" {
  value = local.model_arn
}

output "docs_bucket" {
  description = "Put knowledge base documents here."
  value       = aws_s3_bucket.docs.id
}

output "invocation_log_group" {
  value = aws_cloudwatch_log_group.invocations.name
}
