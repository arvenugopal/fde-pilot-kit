output "prefix" {
  description = "app-environment, for example policy-assistant-dev."
  value       = local.prefix
}

output "names" {
  description = "Map of component to full name."
  value       = local.names
}

output "tags" {
  description = "Standard tags plus extra tags."
  value       = local.tags
}
