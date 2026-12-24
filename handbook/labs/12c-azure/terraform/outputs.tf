output "ai_endpoint" {
  description = "Endpoint of the Foundry resource. Inside the VNet it resolves to a private IP."
  value       = azurerm_cognitive_account.ai.endpoint
}

output "app_identity_client_id" {
  description = "Client id the app passes to ManagedIdentityCredential."
  value       = azurerm_user_assigned_identity.app.client_id
}

output "key_vault_uri" {
  value = azurerm_key_vault.this.vault_uri
}

output "log_analytics_workspace_id" {
  value = azurerm_log_analytics_workspace.this.id
}
