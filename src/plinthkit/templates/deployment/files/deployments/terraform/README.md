# Terraform

Terraform describes infrastructure as code: resources are declared in `.tf`
files, reviewed like code, and created with `terraform apply`.

This folder is deliberately cloud-neutral. It sets naming and tagging
conventions and creates no resources, so nothing here assumes AWS, Azure or
Google Cloud.

| File | Purpose |
|---|---|
| `versions.tf` | Terraform version; add the cloud provider and remote state here |
| `variables.tf` | Inputs: project name, environment, image, port, tags |
| `main.tf` | Shared naming (`local.name_prefix`) and tags (`local.common_tags`) |
| `outputs.tf` | Values other tools can read after `apply` |
| `environments/*.tfvars` | Per-environment values (no secrets) |

## Use

```bash
cd deployments/terraform
terraform init
terraform validate
terraform plan -var-file=environments/development.tfvars
```

## Before adding real resources

1. Choose the cloud provider and add it to `versions.tf`.
2. Configure a remote backend so state (Terraform's record of what exists)
   is shared and locked.
3. Keep secrets out of `.tfvars` files; read them from the cloud's secrets
   manager or from CI secrets.
