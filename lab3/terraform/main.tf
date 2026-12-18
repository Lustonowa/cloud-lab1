
terraform {
  required_version = ">= 1.5.0"


  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }

    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

resource "random_string" "suffix" {
  length  = 6
  special = false
  upper   = false
}

resource "azurerm_resource_group" "lab3" {
  name     = "rg-iot-lab3"
  location = var.location

  tags = {
    project     = "cloud-labs-2026"
    lab         = "lab3"
    environment = "development"
  }
}

resource "azurerm_storage_account" "lab3" {
  name                     = "stiotlab3${random_string.suffix.result}"
  resource_group_name      = azurerm_resource_group.lab3.name
  location                 = azurerm_resource_group.lab3.location
  account_tier             = "Standard"
  account_replication_type = "LRS"

  tags = {
    project = "cloud-labs-2026"
    lab     = "lab3"
  }
}


resource "azurerm_servicebus_namespace" "lab3" {
  name                = "sb-iot-lab3-${random_string.suffix.result}"
  location            = azurerm_resource_group.lab3.location
  resource_group_name = azurerm_resource_group.lab3.name
  sku                 = "Basic"

  tags = {
    project = "cloud-labs-2026"
    lab     = "lab3"
  }
}

resource "azurerm_servicebus_queue" "sensor_messages" {
  name         = "sensor-messages"
  namespace_id = azurerm_servicebus_namespace.lab3.id
}
