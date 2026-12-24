variable "app_name" {
  description = "Short app name, lower case, used in every resource name."
  type        = string
  default     = "policy-assistant"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,23}$", var.app_name))
    error_message = "app_name: 3-24 chars, lower case, digits and hyphens."
  }
}

variable "environment" {
  description = "Which environment this copy is for."
  type        = string

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging or prod."
  }
}

variable "owner" {
  description = "Team that is called when something breaks."
  type        = string
}

variable "cost_centre" {
  description = "Cost centre for the monthly bill, for example cc-1234."
  type        = string

  validation {
    condition     = can(regex("^cc-[0-9]{4}$", var.cost_centre))
    error_message = "cost_centre must look like cc-1234."
  }
}

variable "extra_tags" {
  description = "More tags. They cannot replace the standard tags."
  type        = map(string)
  default     = {}
}
