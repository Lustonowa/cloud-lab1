
variable "subscription_id" {
  description = "Azure Subscription ID"
  type        = string
}

variable "location" {
  description = "Azure region for Lab 3 resources"
  type        = string
  default     = "polandcentral"
}

variable "db_admin_login" {
  description = "PostgreSQL administrator username"
  type        = string
  default     = "iotadmin"
}

variable "db_admin_password" {
  description = "PostgreSQL administrator password"
  type        = string
  sensitive   = true
}

variable "sensor_api_key" {
  description = "API key used by IoT sensors"
  type        = string
  sensitive   = true
}
