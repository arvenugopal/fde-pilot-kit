mock_provider "google" {}

variables {
  project_id      = "example-project"
  name            = "hr-policy-assistant"
  image_tag       = "abc1234"
  invoker_members = ["group:pilot-users@example.com"]
}

run "secure_defaults" {
  command = plan

  assert {
    condition     = google_cloud_run_v2_service.this.ingress == "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"
    error_message = "ingress must default to the load balancer only"
  }
  assert {
    condition     = google_artifact_registry_repository.this.docker_config[0].immutable_tags
    error_message = "image tags must be immutable"
  }
  assert {
    condition     = length(google_cloud_run_v2_service_iam_member.invokers) == 1
    error_message = "only the listed invokers get access"
  }
  assert {
    condition     = length(google_secret_manager_secret_iam_member.model_key) == 0
    error_message = "no secret access unless a secret is configured"
  }
}

run "rejects_public_invoker" {
  command = plan
  variables {
    invoker_members = ["allUsers"]
  }
  expect_failures = [var.invoker_members]
}
