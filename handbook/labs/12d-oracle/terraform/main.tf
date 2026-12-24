# A private landing zone for an OCI Generative AI pilot in Singapore.
# One compartment, a VCN with a private subnet that reaches Oracle
# services through a service gateway, one app identity with a narrow
# policy, a Vault key, and a private, versioned, encrypted bucket.
# The course runs plan and test only. Never apply this in the course.

locals {
  compartment_name = "${var.name}-ai"
  dynamic_group    = "${var.name}-app-dg"
  bucket_name      = "${var.name}-rag-docs"
  tags             = merge({ app = var.name, managed_by = "terraform" }, var.freeform_tags)

  # The "All <region> Services in Oracle Services Network" entry.
  osn_service = data.oci_core_services.all.services[0]
}

data "oci_core_services" "all" {
  filter {
    name   = "name"
    values = ["All .* Services In Oracle Services Network"]
    regex  = true
  }
}

data "oci_objectstorage_namespace" "this" {
  compartment_id = var.tenancy_ocid
}

resource "oci_identity_compartment" "ai" {
  compartment_id = var.parent_compartment_ocid
  name           = local.compartment_name
  description    = "AI pilot for ${var.name}"
  freeform_tags  = local.tags
}

# [region network]
resource "oci_core_vcn" "this" {
  compartment_id = oci_identity_compartment.ai.id
  cidr_blocks    = [var.vcn_cidr]
  display_name   = "vcn-${var.name}"
  dns_label      = "aivcn"
  freeform_tags  = local.tags
}

resource "oci_core_service_gateway" "this" {
  compartment_id = oci_identity_compartment.ai.id
  vcn_id         = oci_core_vcn.this.id
  display_name   = "sgw-${var.name}"
  freeform_tags  = local.tags

  services {
    service_id = local.osn_service.id
  }
}

resource "oci_core_route_table" "private" {
  compartment_id = oci_identity_compartment.ai.id
  vcn_id         = oci_core_vcn.this.id
  display_name   = "rt-private-${var.name}"
  freeform_tags  = local.tags

  route_rules {
    destination       = local.osn_service.cidr_block
    destination_type  = "SERVICE_CIDR_BLOCK"
    network_entity_id = oci_core_service_gateway.this.id
    description       = "Oracle services, never over the internet"
  }
}
# [end network]

resource "oci_core_security_list" "private" {
  compartment_id = oci_identity_compartment.ai.id
  vcn_id         = oci_core_vcn.this.id
  display_name   = "sl-private-${var.name}"
  freeform_tags  = local.tags

  egress_security_rules {
    destination      = local.osn_service.cidr_block
    destination_type = "SERVICE_CIDR_BLOCK"
    protocol         = "6"
    description      = "HTTPS to Oracle services only"

    tcp_options {
      min = 443
      max = 443
    }
  }

  ingress_security_rules {
    source      = var.vcn_cidr
    protocol    = "6"
    description = "HTTPS from inside the VCN only"

    tcp_options {
      min = 443
      max = 443
    }
  }
}

# [region subnet]
resource "oci_core_subnet" "private" {
  compartment_id             = oci_identity_compartment.ai.id
  vcn_id                     = oci_core_vcn.this.id
  cidr_block                 = cidrsubnet(var.vcn_cidr, 8, 10)
  display_name               = "snet-private-${var.name}"
  dns_label                  = "private"
  prohibit_public_ip_on_vnic = true
  prohibit_internet_ingress  = true
  route_table_id             = oci_core_route_table.private.id
  security_list_ids          = [oci_core_security_list.private.id]
  freeform_tags              = local.tags
}
# [end subnet]

# [region iam]
resource "oci_identity_dynamic_group" "app" {
  compartment_id = var.tenancy_ocid
  name           = local.dynamic_group
  description    = "Functions of ${var.name} in the AI compartment"
  matching_rule  = "ALL {resource.type = 'fnfunc', resource.compartment.id = '${oci_identity_compartment.ai.id}'}"
}

resource "oci_identity_policy" "app" {
  compartment_id = var.parent_compartment_ocid
  name           = "${var.name}-app-policy"
  description    = "What the ${var.name} app may do, and nothing more"
  statements = [
    "allow dynamic-group ${local.dynamic_group} to use generative-ai-family in compartment ${local.compartment_name}",
    "allow dynamic-group ${local.dynamic_group} to read objects in compartment ${local.compartment_name} where target.bucket.name = '${local.bucket_name}'",
  ]
}
# [end iam]

# [region key]
resource "oci_kms_vault" "this" {
  compartment_id = oci_identity_compartment.ai.id
  display_name   = "vault-${var.name}"
  vault_type     = "DEFAULT"
  freeform_tags  = local.tags
}

resource "oci_kms_key" "docs" {
  compartment_id      = oci_identity_compartment.ai.id
  display_name        = "key-${var.name}-docs"
  management_endpoint = oci_kms_vault.this.management_endpoint
  protection_mode     = "HSM"
  freeform_tags       = local.tags

  key_shape {
    algorithm = "AES"
    length    = 32
  }
}
# [end key]

# Object Storage itself must be allowed to use the key.
resource "oci_identity_policy" "storage_keys" {
  compartment_id = var.parent_compartment_ocid
  name           = "${var.name}-storage-keys"
  description    = "Object Storage may use the docs key, only that key"
  statements = [
    "allow service objectstorage-${var.region} to use keys in compartment ${local.compartment_name} where target.key.id = '${oci_kms_key.docs.id}'",
  ]
}

# [region bucket]
resource "oci_objectstorage_bucket" "docs" {
  compartment_id        = oci_identity_compartment.ai.id
  namespace             = data.oci_objectstorage_namespace.this.namespace
  name                  = local.bucket_name
  access_type           = "NoPublicAccess"
  kms_key_id            = oci_kms_key.docs.id
  versioning            = "Enabled"
  object_events_enabled = true
  freeform_tags         = local.tags

  depends_on = [oci_identity_policy.storage_keys]
}
# [end bucket]
