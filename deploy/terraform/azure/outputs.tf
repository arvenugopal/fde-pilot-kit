output "service_fqdn" {
  value = azurerm_container_app.this.ingress[0].fqdn
}

output "identity_client_id" {
  value = azurerm_user_assigned_identity.this.client_id
}
