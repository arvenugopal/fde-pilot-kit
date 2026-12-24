variable "app_name" {
  description = "Short app name."
  type        = string
}

variable "environment" {
  description = "dev, staging or prod. The root module validates it."
  type        = string
}

variable "owner" {
  description = "Owning team."
  type        = string
}

variable "cost_centre" {
  description = "Cost centre."
  type        = string
}

variable "extra_tags" {
  description = "More tags; the standard tags win on a clash."
  type        = map(string)
  default     = {}
}
