# Python Inventory Management System – Dockerized

## Project Overview

This project is a Python-based Inventory Monitoring System that processes stock details and transaction data, validates inventory records, identifies mismatches, detects unusual consumption, and generates inventory reports.

The application is containerized using Docker to provide a consistent execution environment.

## Technologies Used

- Python 3.14
- Docker
- Docker Volumes
- CSV File Processing
- Python Logging

## Project Structure

```text
Python_testing/
├── practise.py
├── transactions.csv
├── stock_details.csv
├── inventory_output.txt
├── inventory.log
├── stock_snapshot.csv
├── final_inventory_report.csv
├── Dockerfile
├── .dockerignore
├── requirements.txt
└── README.md
```

## Docker Configuration

The Dockerfile uses the official Python 3.14 slim image.

Environment variables:

| Variable | Description |
|---|---|
| DATA_DIR | Directory for inventory data and reports |
| TRANSACTIONS_FILE | Transaction input CSV path |
| STOCK_FILE | Stock details CSV path |

A named Docker volume called `inventory-data` is used to persist inventory files and generated reports.

## Build Docker Image

```bash
docker build -t inventory-monitoring:v1 .
```

## Create Docker Volume

```bash
docker volume create inventory-data
```

## Run Docker Container

```bash
docker run --name inventory-container \
  -e DATA_DIR=/app/data \
  -e TRANSACTIONS_FILE=/app/data/transactions.csv \
  -e STOCK_FILE=/app/data/stock_details.csv \
  -v inventory-data:/app/data \
  inventory-monitoring:v1
```

Note: The application is a batch-processing program. The container exits after the inventory processing is completed.

## Verify Container

```bash
docker ps -a
```

A successful execution should display:

```text
Exited (0)
```

## Access Generated Reports

Copy generated files from the container:

```bash
docker cp inventory-container:/app/data/inventory_output.txt .
docker cp inventory-container:/app/data/inventory.log .
docker cp inventory-container:/app/data/stock_snapshot.csv .
docker cp inventory-container:/app/data/final_inventory_report.csv .
```

## Generated Outputs

- `inventory_output.txt` – Application execution output.
- `inventory.log` – Application activity and error logs.
- `stock_snapshot.csv` – Inventory stock snapshot.
- `final_inventory_report.csv` – Final inventory comparison report.

## Docker Image Information

Image name: `inventory-monitoring`

Image tag: `v1`

Container name: `inventory-container`

Volume name: `inventory-data`

## Conclusion

The Python Inventory Management System was successfully containerized using Docker. The Docker image was built, a container was executed, and inventory reports were generated inside the container. Docker volumes provide persistent storage for inventory data and reports.