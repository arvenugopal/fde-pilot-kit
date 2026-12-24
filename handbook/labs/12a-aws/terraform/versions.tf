terraform {
  # 1.11 or later: the tests use override_during = plan.
  required_version = ">= 1.11"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.80"
    }
  }
}

provider "aws" {
  region = var.region

  default_tags {
    tags = {
      app        = var.name
      managed_by = "terraform"
      data_class = "confidential"
    }
  }
}
