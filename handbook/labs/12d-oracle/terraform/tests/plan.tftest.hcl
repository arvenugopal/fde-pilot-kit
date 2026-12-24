# Runs `terraform plan` against a fake oci provider. No OCI account,
# no network calls, nothing is created. Run: terraform test

mock_provider "oci" {
  # Data sources need believable answers, or the plan has nothing to use.
  mock_data "oci_core_services" {
    defaults = {
      services = [{
        id          = "ocid1.service.oc1.ap-singapore-1.exampleuniqueid"
        name        = "All SIN Services In Oracle Services Network"
        description = "All SIN Services In Oracle Services Network"
        cidr_block  = "all-sin-services-in-oracle-services-network"
      }]
    }
  }

  mock_data "oci_objectstorage_namespace" {
    defaults = {
      namespace = "examplenamespace"
    }
  }
}

variables {
  tenancy_ocid            = "ocid1.tenancy.oc1..exampletenancy"
  parent_compartment_ocid = "ocid1.compartment.oc1..exampleparent"
  name                    = "sgbank"
}

run "secure_defaults" {
  command = plan

  assert {
    condition     = var.region == "ap-singapore-1"
    error_message = "the default region must be Singapore (ap-singapore-1)"
  }
  assert {
    condition     = oci_core_subnet.private.prohibit_public_ip_on_vnic == true
    error_message = "the subnet must not give public IP addresses"
  }
  assert {
    condition     = oci_core_subnet.private.prohibit_internet_ingress == true
    error_message = "the subnet must block traffic in from the internet"
  }
  assert {
    condition     = anytrue([for r in oci_core_route_table.private.route_rules : r.destination_type == "SERVICE_CIDR_BLOCK"])
    error_message = "the private subnet must route Oracle services to the service gateway"
  }
  assert {
    condition     = alltrue([for r in oci_core_route_table.private.route_rules : r.destination != "0.0.0.0/0"])
    error_message = "the private route table must have no default route to the internet"
  }
  assert {
    condition     = contains(oci_identity_policy.app.statements, "allow dynamic-group sgbank-app-dg to use generative-ai-family in compartment sgbank-ai")
    error_message = "the app may use Generative AI in its own compartment"
  }
  assert {
    condition     = alltrue([for s in oci_identity_policy.app.statements : !strcontains(lower(s), " to manage ")])
    error_message = "the app policy must not use the manage verb"
  }
  assert {
    condition     = alltrue([for s in oci_identity_policy.app.statements : !strcontains(lower(s), " in tenancy")])
    error_message = "every app statement must name a compartment"
  }
  assert {
    condition     = oci_identity_dynamic_group.app.compartment_id == "ocid1.tenancy.oc1..exampletenancy"
    error_message = "dynamic groups are created in the tenancy (root) compartment"
  }
  assert {
    condition     = oci_kms_key.docs.protection_mode == "HSM"
    error_message = "the key must live in a hardware security module"
  }
  assert {
    condition     = oci_kms_key.docs.key_shape[0].algorithm == "AES" && oci_kms_key.docs.key_shape[0].length == 32
    error_message = "use an AES-256 key (32 bytes)"
  }
  assert {
    condition     = oci_objectstorage_bucket.docs.access_type == "NoPublicAccess"
    error_message = "the bucket must not be public"
  }
  assert {
    condition     = oci_objectstorage_bucket.docs.versioning == "Enabled"
    error_message = "the bucket must keep old versions"
  }
  assert {
    condition     = oci_objectstorage_bucket.docs.namespace == "examplenamespace"
    error_message = "the bucket uses the tenancy's Object Storage namespace"
  }
}

run "rejects_bad_name" {
  command = plan

  variables {
    name = "Bad_Name!"
  }

  expect_failures = [var.name]
}
