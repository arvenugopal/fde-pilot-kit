terraform {
  # 1.11 or later: the tests use override_during = plan.
  required_version = ">= 1.11"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region

  default_labels = {
    app        = var.name
    managed_by = "terraform"
    data_class = "confidential"
  }
}
