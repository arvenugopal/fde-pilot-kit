# Runs `terraform plan` against a fake azurerm provider. No Azure account,
# no network calls, nothing is created. Run: terraform test

mock_provider "azurerm" {}

variables {
  subscription_id = "00000000-0000-0000-0000-000000000000"
  tenant_id       = "11111111-1111-1111-1111-111111111111"
  name            = "sgbank-assist"
}

run "secure_defaults" {
  command = plan

  assert {
    condition     = azurerm_resource_group.this.location == "southeastasia"
    error_message = "the default region must be Singapore (southeastasia)"
  }
  assert {
    condition     = azurerm_cognitive_account.ai.kind == "AIServices"
    error_message = "use a Foundry resource (kind AIServices)"
  }
  assert {
    condition     = azurerm_cognitive_account.ai.local_auth_enabled == false
    error_message = "API keys must be off: local_auth_enabled = false"
  }
  assert {
    condition     = azurerm_cognitive_account.ai.public_network_access_enabled == false
    error_message = "the AI account must not be reachable from the internet"
  }
  assert {
    condition     = azurerm_cognitive_account.ai.custom_subdomain_name == "ais-sgbank-assist"
    error_message = "Entra ID sign-in needs a custom subdomain"
  }
  assert {
    condition     = azurerm_cognitive_account.ai.network_acls[0].default_action == "Deny"
    error_message = "the network ACL must deny by default"
  }
  assert {
    condition     = length(azurerm_private_dns_zone.ai) == 3
    error_message = "a Foundry resource needs three private DNS zones"
  }
  assert {
    condition     = contains(keys(azurerm_private_dns_zone.ai), "privatelink.openai.azure.com")
    error_message = "the OpenAI host name needs its private DNS zone"
  }
  assert {
    condition     = contains(azurerm_private_endpoint.ai.private_service_connection[0].subresource_names, "account")
    error_message = "the private endpoint must target the account sub-resource"
  }
  assert {
    condition     = azurerm_role_assignment.app_openai_user.role_definition_name == "Cognitive Services OpenAI User"
    error_message = "the app gets the inference role only"
  }
  assert {
    condition     = azurerm_role_assignment.app_openai_user.principal_type == "ServicePrincipal"
    error_message = "the role goes to the managed identity, not a person"
  }
  assert {
    condition     = azurerm_key_vault.this.purge_protection_enabled == true
    error_message = "Key Vault needs purge protection"
  }
  assert {
    condition     = azurerm_key_vault.this.rbac_authorization_enabled == true
    error_message = "Key Vault must use Azure RBAC, not access policies"
  }
  assert {
    condition     = azurerm_key_vault.this.public_network_access_enabled == false
    error_message = "Key Vault must not be public"
  }
  assert {
    condition     = anytrue([for l in azurerm_monitor_diagnostic_setting.ai.enabled_log : l.category_group == "allLogs"])
    error_message = "send all AI account logs to Log Analytics"
  }
}

run "rejects_bad_name" {
  command = plan

  variables {
    name = "Bad_Name!"
  }

  expect_failures = [var.name]
}
