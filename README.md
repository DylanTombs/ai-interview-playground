# Fulfillment Service

A service for allocating customer orders against warehouse stock. Given an
order (a customer id and a list of sku/quantity lines), the service picks a
warehouse with enough stock for each line, reserves that stock, and opens a
shipment record.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running the API

```bash
uvicorn fulfillment.api.app:app --reload
```

The app seeds two sample skus (`sku-widget`, `sku-gadget`) across two
warehouses (`wh-east`, `wh-west`) with 50 units each on startup.

Example:

```bash
curl -X POST localhost:8000/orders \
  -H 'Content-Type: application/json' \
  -d '{"customer_id": "cust-1", "lines": [{"sku_id": "sku-widget", "quantity": 5}]}'

curl localhost:8000/inventory/sku-widget/wh-east/available
```

## Running tests

```bash
pytest
```
