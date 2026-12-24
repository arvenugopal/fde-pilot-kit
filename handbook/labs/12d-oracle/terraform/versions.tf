terraform {
  required_version = ">= 1.7"
  required_providers {
    oci = {
      source  = "oracle/oci"
      version = "~> 7.0"
    }
  }
}

# With your own account, plan reads ~/.oci/config (API key sign-in).
# The tests use a mock provider, so `terraform test` needs no account.
provider "oci" {
  region = var.region
}
