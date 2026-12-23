variable "project_id" {
  type = string
}

variable "name" {
  type = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,39}$", var.name))
    error_message = "Use 3 to 40 lowercase letters, digits and hyphens, starting with a letter."
  }
}

variable "region" {
  type    = string
  default = "asia-southeast1"
}

variable "image_tag" {
  type = string
}

variable "cpu" {
  type    = string
  default = "1"
}

variable "memory" {
  type    = string
  default = "1Gi"
}

variable "min_instances" {
  type    = number
  default = 0
}

variable "max_instances" {
  type    = number
  default = 3
}

variable "max_concurrency" {
  type    = number
  default = 40
}

variable "ingress" {
  description = "INGRESS_TRAFFIC_ALL, INGRESS_TRAFFIC_INTERNAL_ONLY or INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER."
  type        = string
  default     = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"
  validation {
    condition     = contains(["INGRESS_TRAFFIC_ALL", "INGRESS_TRAFFIC_INTERNAL_ONLY", "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"], var.ingress)
    error_message = "Unknown ingress setting."
  }
}

variable "invoker_members" {
  description = "Who may call the service, for example group:pilot-users@example.com. Never allUsers."
  type        = list(string)
  default     = []
  validation {
    condition     = !contains(var.invoker_members, "allUsers") && !contains(var.invoker_members, "allAuthenticatedUsers")
    error_message = "Public invokers are not allowed for a pilot holding customer data."
  }
}

variable "environment" {
  type    = map(string)
  default = {}
}

variable "model_api_key_secret_id" {
  description = "Secret Manager secret id with the model API key. Empty for local models or the baseline."
  type        = string
  default     = ""
}

variable "model_api_key_env" {
  type    = string
  default = "OPENAI_API_KEY"
}

variable "deletion_protection" {
  type    = bool
  default = true
}

variable "labels" {
  type    = map(string)
  default = {}
}
