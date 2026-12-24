output "service_account_email" {
  description = "The identity the app runs as."
  value       = google_service_account.app.email
}

output "service_uri" {
  description = "Reachable only from inside the VPC or the project."
  value       = google_cloud_run_v2_service.app.uri
}

output "docs_bucket" {
  description = "Put the RAG source documents here."
  value       = google_storage_bucket.docs.name
}

output "kms_key_id" {
  value = google_kms_crypto_key.docs.id
}
