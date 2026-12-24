variable "name" {
  description = "Short name of the app. Used in resource names."
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,23}$", var.name))
    error_message = "Use 3 to 24 lowercase letters, digits and hyphens."
  }
}

variable "region" {
  description = "AWS Region. ap-southeast-1 is Singapore."
  type        = string
  default     = "ap-southeast-1"
}

variable "vpc_cidr" {
  description = "Private address range of the new VPC."
  type        = string
  default     = "10.20.0.0/16"
  validation {
    condition     = can(cidrnetmask(var.vpc_cidr))
    error_message = "Give an IPv4 range like 10.20.0.0/16."
  }
}

variable "azs" {
  description = "Two availability zones in the Region."
  type        = list(string)
  default     = ["ap-southeast-1a", "ap-southeast-1b"]
  validation {
    condition     = alltrue([for z in var.azs : startswith(z, var.region)])
    error_message = "Every zone must belong to var.region."
  }
}

variable "model_id" {
  description = "Bedrock model ID for in-Region calls (not a profile)."
  type        = string
  default     = "anthropic.claude-sonnet-5"
  validation {
    condition     = !can(regex("^(global|apac|us|eu|au|in)\\.", var.model_id))
    error_message = "Profile IDs route to other Regions. Use a model ID."
  }
}

variable "log_retention_days" {
  description = "Days to keep model invocation logs. Your bank decides."
  type        = number
  default     = 365
  validation {
    condition     = contains([90, 180, 365, 731, 1827, 3653], var.log_retention_days)
    error_message = "Use 90, 180, 365, 731, 1827 or 3653 days."
  }
}
