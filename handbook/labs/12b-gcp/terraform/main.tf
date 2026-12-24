# A private Vertex AI app in one region (Singapore by default).
# Review it with `terraform plan`. The course never runs `apply`.

locals {
  services = toset([
    "aiplatform.googleapis.com",
    "cloudkms.googleapis.com",
    "compute.googleapis.com",
    "run.googleapis.com",
    "storage.googleapis.com",
  ])
  app_member = "serviceAccount:${google_service_account.app.email}"
}

resource "google_project_service" "apis" {
  for_each           = local.services
  service            = each.value
  disable_on_destroy = false
}

# [region identity]
resource "google_service_account" "app" {
  account_id   = "${var.name}-app"
  display_name = "Runtime identity of ${var.name}"
  description  = "Calls Vertex AI models. No keys: Cloud Run lends it."
}

resource "google_project_iam_member" "app_ai_user" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = local.app_member
}
# [end identity]

# [region audit]
# Data Access audit logs are off until you turn them on.
resource "google_project_iam_audit_config" "aiplatform" {
  project = var.project_id
  service = "aiplatform.googleapis.com"

  audit_log_config {
    log_type = "ADMIN_READ"
  }
  audit_log_config {
    log_type = "DATA_READ"
  }
  audit_log_config {
    log_type = "DATA_WRITE"
  }
}
# [end audit]

# [region network]
resource "google_compute_network" "this" {
  name                    = "${var.name}-vpc"
  auto_create_subnetworks = false
  routing_mode            = "REGIONAL"

  depends_on = [google_project_service.apis]
}

resource "google_compute_subnetwork" "app" {
  name                     = "${var.name}-app"
  region                   = var.region
  network                  = google_compute_network.this.id
  ip_cidr_range            = var.subnet_cidr
  private_ip_google_access = true # reach Google APIs with no public IP

  log_config {
    aggregation_interval = "INTERVAL_5_SEC"
    flow_sampling        = 0.5
    metadata             = "INCLUDE_ALL_METADATA"
  }
}
# [end network]

# [region kms]
resource "google_kms_key_ring" "this" {
  name     = var.name
  location = var.region

  depends_on = [google_project_service.apis]
}

resource "google_kms_crypto_key" "docs" {
  name            = "docs"
  key_ring        = google_kms_key_ring.this.id
  rotation_period = "${var.key_rotation_days * 86400}s"
}

# Cloud Storage encrypts with the key through its own service agent.
data "google_storage_project_service_account" "gcs" {}

resource "google_kms_crypto_key_iam_member" "gcs_uses_key" {
  crypto_key_id = google_kms_crypto_key.docs.id
  role          = "roles/cloudkms.cryptoKeyEncrypterDecrypter"
  member = join("", [
    "serviceAccount:",
    data.google_storage_project_service_account.gcs.email_address,
  ])
}
# [end kms]

# [region bucket]
resource "google_storage_bucket" "docs" {
  name                        = "${var.project_id}-${var.name}-docs"
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = false

  versioning {
    enabled = true
  }

  encryption {
    default_kms_key_name = google_kms_crypto_key.docs.id
  }

  depends_on = [google_kms_crypto_key_iam_member.gcs_uses_key]
}

resource "google_storage_bucket_iam_member" "app_reads_docs" {
  bucket = google_storage_bucket.docs.name
  role   = "roles/storage.objectViewer"
  member = local.app_member
}
# [end bucket]

# [region run]
resource "google_cloud_run_v2_service" "app" {
  name                = var.name
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_INTERNAL_ONLY"
  deletion_protection = var.deletion_protection

  template {
    service_account = google_service_account.app.email

    vpc_access {
      egress = "ALL_TRAFFIC" # Google API calls leave through our VPC

      network_interfaces {
        network    = google_compute_network.this.name
        subnetwork = google_compute_subnetwork.app.name
      }
    }

    containers {
      image = var.image

      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "GOOGLE_CLOUD_LOCATION"
        value = var.model_location
      }
      env {
        name  = "DOCS_BUCKET"
        value = google_storage_bucket.docs.name
      }
    }
  }

  depends_on = [google_project_service.apis]
}

resource "google_cloud_run_v2_service_iam_member" "invokers" {
  for_each = toset(var.invoker_members)
  name     = google_cloud_run_v2_service.app.name
  location = var.region
  role     = "roles/run.invoker"
  member   = each.value
}
# [end run]
