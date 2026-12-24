output "compartment_id" {
  value = oci_identity_compartment.ai.id
}

output "private_subnet_id" {
  description = "Put your Function or OKE nodes in this subnet."
  value       = oci_core_subnet.private.id
}

output "bucket_name" {
  value = oci_objectstorage_bucket.docs.name
}

output "app_policy_statements" {
  description = "Read these aloud to the security team."
  value       = oci_identity_policy.app.statements
}
