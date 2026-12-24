terraform {
  required_version = ">= 1.7"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

# azurerm 4.x needs features {} and a subscription id. The tests pass a
# fake id, so `terraform test` needs no Azure account.
provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}
