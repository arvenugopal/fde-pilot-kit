mock_provider "google" {}

run "scale_and_audit_limits" {
  command = plan

  assert {
    condition     = google_cloud_run_v2_service.this.template[0].scaling[0].max_instance_count <= 5
    error_message = "cap the service at 5 instances"
  }

  assert {
    condition     = contains([for e in google_cloud_run_v2_service.this.template[0].containers[0].env : e.value if e.name == "FDE_AUDIT_LOG"], "stdout")
    error_message = "the audit log must go to Cloud Logging through stdout"
  }
}

run "public_invoker_is_refused" {
  command = plan
  variables {
    invoker_members = ["allUsers"]
  }
  expect_failures = [var.invoker_members]
}
