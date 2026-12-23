variable "subscription_id" {
  type = string
}

variable "name" {
  type = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,24}$", var.name))
    error_message = "Use 3 to 25 lowercase letters, digits and hyphens, starting with a letter."
  }
}

variable "location" {
  type    = string
  default = "southeastasia"
}

variable "registry_server" {
  description = "Login server of your Azure Container Registry, for example myacr.azurecr.io."
  type        = string
}

variable "registry_id" {
  description = "Resource id of that registry (for the AcrPull role assignment)."
  type        = string
}

variable "image_tag" {
  type = string
}

variable "cpu" {
  type    = number
  default = 1
}

variable "memory" {
  type    = string
  default = "2Gi"
}

variable "min_replicas" {
  type    = number
  default = 1
}

variable "max_replicas" {
  type    = number
  default = 3
}

variable "external" {
  description = "Expose outside the environment. The service has no user login of its own: front it with Entra ID auth or an API gateway."
  type        = bool
  default     = false
}

variable "environment" {
  type    = map(string)
  default = {}
}

variable "key_vault_id" {
  type    = string
  default = ""
}

variable "model_api_key_secret_id" {
  description = "Key Vault secret id (versionless URI) with the model API key. Empty for local models or the baseline."
  type        = string
  default     = ""
}

variable "model_api_key_env" {
  type    = string
  default = "OPENAI_API_KEY"
}

variable "log_retention_days" {
  type    = number
  default = 90
}

variable "tags" {
  type    = map(string)
  default = {}
}
