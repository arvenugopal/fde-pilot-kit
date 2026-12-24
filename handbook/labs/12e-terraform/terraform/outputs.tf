output "name_prefix" {
  description = "Prefix for every resource of this app and environment."
  value       = module.naming.prefix
}

output "names" {
  description = "One name per component."
  value       = module.naming.names
}

output "tags" {
  description = "Tags to put on every resource."
  value       = module.naming.tags
}

output "bucket_name" {
  description = "Globally unique bucket name (known after apply)."
  value       = "${module.naming.names["docs"]}-${random_id.suffix.hex}"
}

output "manifest_path" {
  description = "Where the manifest file is written."
  value       = local_file.manifest.filename
}
