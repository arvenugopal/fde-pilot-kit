variable "name" {
  description = "Service name; also the ECR repository name."
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,39}$", var.name))
    error_message = "Use 3 to 40 lowercase letters, digits and hyphens, starting with a letter."
  }
}

variable "region" {
  type    = string
  default = "ap-southeast-1"
}

variable "image_tag" {
  description = "Image tag to run. Tags are immutable; use the git SHA."
  type        = string
}

variable "cpu" {
  type    = string
  default = "1024"
}

variable "memory" {
  type    = string
  default = "2048"
}

variable "min_instances" {
  type    = number
  default = 1
}

variable "max_instances" {
  type    = number
  default = 3
}

variable "max_concurrency" {
  type    = number
  default = 50
}

variable "environment" {
  description = "Extra environment variables (no secrets)."
  type        = map(string)
  default     = {}
}

variable "model_api_key_secret_arn" {
  description = "Secrets Manager ARN holding the model API key. Empty for local models or the baseline."
  type        = string
  default     = ""
}

variable "model_api_key_env" {
  description = "Environment variable name the key is exposed as."
  type        = string
  default     = "OPENAI_API_KEY"
}

variable "public" {
  description = "Public endpoint. The service has no user login of its own: put it behind your identity proxy or WAF."
  type        = bool
  default     = true
}

variable "waf_web_acl_arn" {
  type    = string
  default = ""
}

variable "tags" {
  type    = map(string)
  default = {}
}
