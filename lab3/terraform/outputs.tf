output "resource_group_name" {
  description = "Azure Resource Group name"
  value       = azurerm_resource_group.lab3.name
}

output "function_app_name" {
  description = "Azure Function App name"
  value       = azurerm_function_app_flex_consumption.lab3.name
}

output "service_bus_namespace" {
  description = "Azure Service Bus namespace"
  value       = azurerm_servicebus_namespace.lab3.name
}

output "postgresql_server_name" {
  description = "PostgreSQL Flexible Server name"
  value       = azurerm_postgresql_flexible_server.lab3.name
}
