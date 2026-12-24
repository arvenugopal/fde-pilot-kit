variable "subscription_id" {
  description = "Your Azure subscription id. Only used by plan, never applied in the course."
  type        = string
}

variable "tenant_id" {
  description = "Your Microsoft Entra tenant id (for Key Vault)."
  type        = string
}

variable "name" {
  description = "Short app name. Used in resource names, so keep it short and unique."
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,15}$", var.name))
    error_message = "Use 3 to 16 lowercase letters, digits and hyphens, starting with a letter."
  }
}

variable "location" {
  description = "Azure region. southeastasia is Singapore."
  type        = string
  default     = "southeastasia"
}

variable "vnet_cidr" {
  description = "Address range of the VNet. Ask the network team for a free range."
  type        = string
  default     = "10.30.0.0/20"
  validation {
    condition     = can(cidrhost(var.vnet_cidr, 0))
    error_message = "vnet_cidr must be a CIDR range such as 10.30.0.0/20."
  }
}

variable "log_retention_days" {
  type    = number
  default = 90
}

variable "tags" {
  type    = map(string)
  default = {}
}
