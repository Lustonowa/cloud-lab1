resource "azurerm_service_plan" "lab3" {
  name                = "plan-iot-lab3-${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.lab3.name
  location            = azurerm_resource_group.lab3.location

  os_type  = "Linux"
  sku_name = "FC1"

  tags = {
    project = "cloud-labs-2026"
    lab     = "lab3"
  }
}

resource "azurerm_storage_container" "function_deployments" {
  name                  = "function-deployments"
  storage_account_id    = azurerm_storage_account.lab3.id
  container_access_type = "private"
}

resource "azurerm_function_app_flex_consumption" "lab3" {
  name                = "func-iot-lab3-${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.lab3.name
  location            = azurerm_resource_group.lab3.location

  service_plan_id = azurerm_service_plan.lab3.id

  storage_container_type      = "blobContainer"
  storage_container_endpoint  = "${azurerm_storage_account.lab3.primary_blob_endpoint}${azurerm_storage_container.function_deployments.name}"
  storage_authentication_type = "StorageAccountConnectionString"
  storage_access_key          = azurerm_storage_account.lab3.primary_access_key

  runtime_name    = "python"
  runtime_version = "3.12"

  maximum_instance_count = 10
  instance_memory_in_mb  = 2048

  https_only = true

  site_config {}

  app_settings = {
    "ServiceBusConnection" = azurerm_servicebus_namespace.lab3.default_primary_connection_string
    "SENSOR_API_KEY"       = var.sensor_api_key
    "DATABASE_URL"         = "postgresql://${var.db_admin_login}:${urlencode(var.db_admin_password)}@${azurerm_postgresql_flexible_server.lab3.fqdn}:5432/iot_sensors?sslmode=require"
  }

  tags = {
    project = "cloud-labs-2026"
    lab     = "lab3"
  }
}