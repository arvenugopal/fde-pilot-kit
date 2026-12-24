# Runs with: terraform init -backend=false && terraform test
# Mocked providers and command = plan: nothing is created, no account.

mock_provider "random" {}

mock_provider "local" {}

variables {
  app_name    = "policy-assistant"
  environment = "dev"
  owner       = "platform-team"
  cost_centre = "cc-1234"
}

run "names_follow_the_pattern" {
  command = plan

  assert {
    condition     = output.name_prefix == "policy-assistant-dev"
    error_message = "prefix must be app-environment"
  }

  assert {
    condition     = output.names["api"] == "policy-assistant-dev-api"
    error_message = "component names must start with the prefix"
  }

  assert {
    condition     = length(output.names) == 4
    error_message = "expected four component names"
  }

  assert {
    condition     = local_file.manifest.filename == "./out/dev-manifest.json"
    error_message = "manifest must be written per environment"
  }
}

run "standard_tags_are_set" {
  command = plan

  variables {
    extra_tags = {
      owner      = "someone-else"
      data_class = "internal"
    }
  }

  assert {
    condition     = output.tags["managed_by"] == "terraform"
    error_message = "every resource must say it is managed by terraform"
  }

  assert {
    condition     = output.tags["owner"] == "platform-team"
    error_message = "extra_tags must not replace the standard owner tag"
  }

  assert {
    condition     = output.tags["data_class"] == "internal"
    error_message = "extra tags must be kept"
  }

  assert {
    condition     = output.tags["criticality"] == "low"
    error_message = "dev is low criticality"
  }
}

run "prod_is_high_criticality" {
  command = plan

  variables {
    environment = "prod"
  }

  assert {
    condition     = output.tags["criticality"] == "high"
    error_message = "prod must be tagged high criticality"
  }
}

run "rejects_an_unknown_environment" {
  command = plan

  variables {
    environment = "production"
  }

  expect_failures = [
    var.environment,
  ]
}

run "rejects_a_bad_app_name" {
  command = plan

  variables {
    app_name = "Policy_Assistant"
  }

  expect_failures = [
    var.app_name,
  ]
}
