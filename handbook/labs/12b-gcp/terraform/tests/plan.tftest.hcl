# Runs with `terraform test`. No Google Cloud project or login needed:
# the mock provider invents emails, IDs and names during the plan.
mock_provider "google" {
  override_during = plan

  # Fixed values for the emails and IDs that the asserts compare. Without
  # them the mock invents values that are unknown at plan time.
  mock_resource "google_service_account" {
    defaults = {
      email = "kb-assistant@sgbank-ai-dev.iam.gserviceaccount.com"
    }
  }
  mock_resource "google_kms_crypto_key" {
    defaults = {
      id = "projects/sgbank-ai-dev/locations/asia-southeast1/keyRings/kb-assistant/cryptoKeys/docs"
    }
  }
  mock_data "google_storage_project_service_account" {
    defaults = {
      email_address = "service-123456789012@gs-project-accounts.iam.gserviceaccount.com"
    }
  }
}

variables {
  project_id      = "sgbank-ai-dev"
  name            = "kb-assistant"
  invoker_members = ["group:branch-staff@example.com"]
}

run "secure_defaults" {
  command = plan

  assert {
    condition     = contains(keys(google_project_service.apis), "aiplatform.googleapis.com")
    error_message = "the Vertex AI API must be enabled"
  }
  assert {
    condition     = google_project_iam_member.app_ai_user.role == "roles/aiplatform.user"
    error_message = "the app gets roles/aiplatform.user and nothing broader"
  }
  assert {
    condition     = google_project_iam_member.app_ai_user.member == "serviceAccount:${google_service_account.app.email}"
    error_message = "the role must go to the app's own service account"
  }
  assert {
    condition     = contains([for c in google_project_iam_audit_config.aiplatform.audit_log_config : c.log_type], "DATA_READ")
    error_message = "Data Access (DATA_READ) audit logs must be on for aiplatform"
  }
  assert {
    condition     = google_compute_subnetwork.app.private_ip_google_access
    error_message = "the subnet must use Private Google Access"
  }
  assert {
    condition     = google_cloud_run_v2_service.app.ingress == "INGRESS_TRAFFIC_INTERNAL_ONLY"
    error_message = "the app must accept internal traffic only"
  }
  assert {
    condition     = google_cloud_run_v2_service.app.template[0].service_account == google_service_account.app.email
    error_message = "the app must run as its own service account"
  }
  assert {
    condition     = google_cloud_run_v2_service.app.template[0].vpc_access[0].egress == "ALL_TRAFFIC"
    error_message = "all outbound traffic must go through the VPC"
  }
  assert {
    condition     = length(google_cloud_run_v2_service_iam_member.invokers) == 1
    error_message = "only the listed invokers get access"
  }
  assert {
    condition     = alltrue([for m in google_cloud_run_v2_service_iam_member.invokers : m.member != "allUsers"])
    error_message = "allUsers must never invoke the app"
  }
  assert {
    condition     = google_kms_crypto_key.docs.rotation_period == "7776000s"
    error_message = "the key must rotate every 90 days by default"
  }
  assert {
    condition     = google_storage_bucket.docs.uniform_bucket_level_access
    error_message = "the bucket must use uniform bucket-level access"
  }
  assert {
    condition     = google_storage_bucket.docs.public_access_prevention == "enforced"
    error_message = "public access prevention must be enforced"
  }
  assert {
    condition     = google_storage_bucket.docs.encryption[0].default_kms_key_name == google_kms_crypto_key.docs.id
    error_message = "the bucket must use our CMEK key"
  }
}

run "rejects_public_invoker" {
  command = plan
  variables {
    invoker_members = ["allUsers"]
  }
  expect_failures = [var.invoker_members]
}

run "rejects_global_model_location" {
  command = plan
  variables {
    model_location = "global"
  }
  expect_failures = [var.model_location]
}

run "rejects_slow_key_rotation" {
  command = plan
  variables {
    key_rotation_days = 730
  }
  expect_failures = [var.key_rotation_days]
}
