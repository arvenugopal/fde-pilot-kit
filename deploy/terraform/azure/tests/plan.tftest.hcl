mock_provider "azurerm" {}

variables {
  subscription_id = "00000000-0000-0000-0000-000000000000"
  name            = "hr-policy-assistant"
  image_tag       = "abc1234"
  registry_server = "exampleacr.azurecr.io"
  registry_id     = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-shared/providers/Microsoft.ContainerRegistry/registries/exampleacr"
}

run "secure_defaults" {
  command = plan

  assert {
    condition     = azurerm_container_app.this.ingress[0].external_enabled == false
    error_message = "ingress must stay internal by default"
  }
  assert {
    condition     = azurerm_container_app.this.identity[0].type == "UserAssigned"
    error_message = "the app must use a user-assigned identity"
  }
  assert {
    condition     = length(azurerm_role_assignment.kv_read) == 0
    error_message = "no Key Vault access unless a secret is configured"
  }
}
