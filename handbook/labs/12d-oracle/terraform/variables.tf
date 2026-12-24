variable "tenancy_ocid" {
  description = "OCID of your tenancy. Dynamic groups live at tenancy level."
  type        = string
}

variable "parent_compartment_ocid" {
  description = "OCID of the compartment that will hold the new AI compartment."
  type        = string
}

variable "region" {
  description = "OCI region. ap-singapore-1 is Singapore."
  type        = string
  default     = "ap-singapore-1"
}

variable "name" {
  description = "Short app name, used in resource names."
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,15}$", var.name))
    error_message = "Use 3 to 16 lowercase letters, digits and hyphens, starting with a letter."
  }
}

variable "vcn_cidr" {
  description = "Address range of the VCN. Ask the network team for a free range."
  type        = string
  default     = "10.40.0.0/16"
  validation {
    condition     = can(cidrhost(var.vcn_cidr, 0))
    error_message = "vcn_cidr must be a CIDR range such as 10.40.0.0/16."
  }
}

variable "freeform_tags" {
  type    = map(string)
  default = {}
}
