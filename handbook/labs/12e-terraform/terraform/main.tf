# No cloud here: the module builds names and tags, random_id makes a
# short suffix, and local_file writes a small manifest. The same module
# would feed the aws, google, azurerm or oci resources of a real stack.

module "naming" {
  source = "./modules/naming"

  app_name    = var.app_name
  environment = var.environment
  owner       = var.owner
  cost_centre = var.cost_centre
  extra_tags  = var.extra_tags
}

# Bucket names must be unique worldwide, so add 4 random hex digits.
# keepers: a new environment gets a new suffix; nothing else does.
resource "random_id" "suffix" {
  byte_length = 2

  keepers = {
    environment = var.environment
  }
}

resource "local_file" "manifest" {
  filename = "${path.module}/out/${var.environment}-manifest.json"

  content = jsonencode({
    names = module.naming.names
    tags  = module.naming.tags
  })

  file_permission = "0644"
}
