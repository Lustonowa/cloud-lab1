
resource "azurerm_postgresql_flexible_server" "lab3" {
  name                = "pg-iot-lab3-${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.lab3.name
  location            = azurerm_resource_group.lab3.location
  zone                = "1"

  version                = "16"
  administrator_login    = var.db_admin_login
  administrator_password = var.db_admin_password

  sku_name   = "B_Standard_B1ms"
  storage_mb = 32768

  backup_retention_days         = 7
  public_network_access_enabled = true

  tags = {
    project = "cloud-labs-2026"
    lab     = "lab3"
  }
}

resource "azurerm_postgresql_flexible_server_database" "lab3" {
  name      = "iot_sensors"
  server_id = azurerm_postgresql_flexible_server.lab3.id
  charset   = "UTF8"
  collation = "en_US.utf8"
}

resource "azurerm_postgresql_flexible_server_firewall_rule" "azure_services" {
  name             = "AllowAzureServices"
  server_id        = azurerm_postgresql_flexible_server.lab3.id
  start_ip_address = "0.0.0.0"
  end_ip_address   = "0.0.0.0"
}