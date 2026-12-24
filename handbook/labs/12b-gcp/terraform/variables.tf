variable "project_id" {
  description = "Your Google Cloud project ID."
  type        = string
}

variable "name" {
  description = "Short name of the app. Used in resource names."
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,19}$", var.name))
    error_message = "Use 3 to 20 lowercase letters, digits and hyphens."
  }
}

variable "region" {
  description = "Region for the app, the key and the bucket."
  type        = string
  default     = "asia-southeast1"
}

variable "model_location" {
  description = "Where the app sends model calls. Not global."
  type        = string
  default     = "asia-southeast1"
  validation {
    condition     = var.model_location != "global"
    error_message = "The global endpoint gives no data residency promise."
  }
}

variable "subnet_cidr" {
  description = "Private address range of the app subnet."
  type        = string
  default     = "10.30.0.0/24"
}

variable "image" {
  description = "Container image of the app. The default is a demo image."
  type        = string
  default     = "us-docker.pkg.dev/cloudrun/container/hello"
}

variable "invoker_members" {
  description = "Who may call the app, e.g. group:staff@example.com."
  type        = list(string)
  default     = []
  validation {
    condition = alltrue([
      for m in var.invoker_members :
      !contains(["allUsers", "allAuthenticatedUsers"], m)
    ])
    error_message = "Public invokers are not allowed for bank data."
  }
}

variable "key_rotation_days" {
  description = "Days between automatic KMS key rotations."
  type        = number
  default     = 90
  validation {
    condition     = var.key_rotation_days >= 1 && var.key_rotation_days <= 365
    error_message = "Rotate the key at least once a year."
  }
}

variable "deletion_protection" {
  description = "Stop Terraform from deleting the Cloud Run service."
  type        = bool
  default     = true
}
