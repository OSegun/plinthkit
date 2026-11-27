# Cloud-neutral starting point. It defines naming and tagging conventions only
# and creates no resources, so `terraform plan` is safe to run anywhere.
#
# Add the provider in versions.tf, then add resources here or in
# modules/<component>/ (for example a container service, object storage and
# a secrets store), using local.name_prefix and local.common_tags.

locals {
  name_prefix = "${var.project_name}-${var.environment}"

  common_tags = merge(
    var.tags,
    {
      project     = var.project_name
      environment = var.environment
      managed_by  = "terraform"
    },
  )
}
