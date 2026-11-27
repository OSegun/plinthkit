output "name_prefix" {
  description = "Prefix applied to resource names in this environment."
  value       = local.name_prefix
}

output "common_tags" {
  description = "Tags applied to every resource."
  value       = local.common_tags
}

output "container_image" {
  description = "Container image the environment runs."
  value       = var.container_image
}
