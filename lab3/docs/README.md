# Lab 3 — IoT Sensor Data Processing Platform

## Overview

This laboratory work implements an IoT sensor data processing platform using Azure Functions, Azure Service Bus, and Azure Database for PostgreSQL.

The system consists of three main components:

1. **Sensor Emulator** — generates readings from temperature, humidity, and light sensors and sends them to the HTTP endpoint.
2. **Azure Functions** — receives, validates, queues, and processes sensor messages.
3. **PostgreSQL Database** — stores sensor readings and provides historical data through an HTTP API.

## Project Structure

```text
lab3/
├── emulator/
│   ├── config.json
│   ├── Dockerfile
│   ├── emulator.py
│   ├── local_receiver.py
│   └── README.md
├── functions/
│   ├── database.py
│   ├── function_app.py
│   ├── host.json
│   ├── local.settings.example.json
│   └── requirements.txt
├── terraform/
│   ├── main.tf
│   ├── variables.tf
│   ├── database.tf
│   ├── functions.tf
│   └── outputs.tf
└── docs/
    └── README.md
```

## Sensor Types

The emulator supports three sensor types:

| Sensor | Type | Unit |
|---|---|---|
| Temperature | temperature | °C |
| Humidity | humidity | % |
| Light | light | lux |

Each sensor has a unique identifier, measurement interval, value range, and location.

## Data Flow

1. The emulator generates sensor readings.
2. Readings are sent to the HTTP ingestion endpoint.
3. The ingestion function validates the API key and message structure.
4. Valid messages are placed into Azure Service Bus.
5. The queue-triggered function processes messages.
6. Processed readings are stored in PostgreSQL.
7. The history endpoint allows clients to retrieve stored measurements.

## Technologies

- Python 3.12
- Azure Functions
- Azure Service Bus
- Azure Database for PostgreSQL
- Terraform
- Docker
- Azurite for local Azure Storage emulation

## Documentation

- [Sensor Emulator](../emulator/README.md)
- [Data Ingestion](INGEST.md)
- [Message Processing](PROCESSING.md)
- [Database and History API](DATA.md)

## Infrastructure

Terraform configuration is located in the `terraform/` directory.

It defines the Azure resources required by the platform:

- Resource Group
- Storage Account
- Azure Service Bus Namespace and Queue
- Azure Function App and Service Plan
- PostgreSQL Flexible Server and Database

Infrastructure deployment is performed separately using Terraform.
