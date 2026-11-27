terraform {
  required_version = ">= 1.5.0"

  # Add the provider for the chosen cloud, for example:
  #
  # required_providers {
  #   aws = {
  #     source  = "hashicorp/aws"
  #     version = "~> 5.0"
  #   }
  # }
  #
  # and configure remote state (a shared, locked state file) before a team uses it:
  #
  # backend "s3" { ... }   # or "azurerm", "gcs", ...
}
