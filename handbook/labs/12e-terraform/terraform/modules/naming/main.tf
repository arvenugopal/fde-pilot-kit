# A module with no resources: it only computes names and tags, so every
# stack of the team names things the same way.
locals {
  prefix = "${var.app_name}-${var.environment}"

  components = ["api", "docs", "jobs", "logs"]

  names = { for c in local.components : c => "${local.prefix}-${c}" }

  criticality = var.environment == "prod" ? "high" : "low"

  standard_tags = {
    app         = var.app_name
    environment = var.environment
    owner       = var.owner
    cost_centre = var.cost_centre
    criticality = local.criticality
    managed_by  = "terraform"
  }

  # merge(): later maps win, so extra tags cannot replace standard ones.
  tags = merge(var.extra_tags, local.standard_tags)
}
