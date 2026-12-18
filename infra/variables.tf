variable "subscription_id" {
  description = "Azure subscription ID selected in Azure CLI."
  type        = string
}

variable "location" {
  description = "Azure region."
  type        = string
  default     = "polandcentral"
}

variable "db_admin_username" {
  description = "PostgreSQL administrator username."
  type        = string
  default     = "pgadminuser"
}

variable "deploy_app" {
  description = "Set true after the application image has been pushed to ACR."
  type        = bool
  default     = false
}

variable "container_image" {
  description = "Full ACR image reference, required when deploy_app is true."
  type        = string
  default     = ""

  validation {
    condition     = !var.deploy_app || length(trimspace(var.container_image)) > 0
    error_message = "Set container_image to the full ACR image reference when deploy_app is true."
  }
}

variable "alert_email" {
  description = "Email address for Azure Monitor alerts."
  type        = string
}