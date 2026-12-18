
resource "azurerm_service_plan" "lab3" {
  name                = "plan-iot-lab3-${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.lab3.name
  location            = azurerm_resource_group.lab3.location

  os_type  = "Linux"
  sku_name = "Y1"

  tags = {
    project = "cloud-labs-2026"
    lab     = "lab3"
  }
}

resource "azurerm_linux_function_app" "lab3" {
  name                = "func-iot-lab3-${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.lab3.name
  location            = azurerm_resource_group.lab3.location

  service_plan_id            = azurerm_service_plan.lab3.id
  storage_account_name       = azurerm_storage_account.lab3.name
  storage_account_access_key = azurerm_storage_account.lab3.primary_access_key

  functions_extension_version = "~4"
  https_only                  = true

  site_config {
    application_stack {
      python_version = "3.12"
    }
  }

  app_settings = {
    "FUNCTIONS_WORKER_RUNTIME" = "python"
    "AzureWebJobsStorage"      = azurerm_storage_account.lab3.primary_connection_string
    "ServiceBusConnection"     = azurerm_servicebus_namespace.lab3.default_primary_connection_string
    "SENSOR_API_KEY"           = var.sensor_api_key
    "DATABASE_URL"             = "postgresql://${var.db_admin_login}:${urlencode(var.db_admin_password)}@${azurerm_postgresql_flexible_server.lab3.fqdn}:5432/iot_sensors?sslmode=require"
  }

  tags = {
    project = "cloud-labs-2026"
    lab     = "lab3"
  }
}
