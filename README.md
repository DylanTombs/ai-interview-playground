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

## Directory map

```
fulfillment/
  models/         Order, InventoryRecord, Reservation, Shipment, Sku, Warehouse
  repositories/   In-memory storage behind a shared Repository interface
  services/       InventoryService, OrderService, AllocationService
  core/           Exceptions and the availability cache
  api/            FastAPI routers
tests/            Unit tests (partial coverage — see below)
```

## Test coverage

`models`, `inventory_repo`, and `inventory_service` have unit tests.
`allocation_service` and the `api` routers do not yet — this predates the
current team and hasn't been backfilled.

## Data model

- A **Sku** is a product. A **Warehouse** is a location that can hold stock.
- An **InventoryRecord** tracks on-hand and reserved quantity for one
  sku at one warehouse.
- An **Order** has one or more **OrderLine**s (sku + quantity).
- Allocating an order creates a **Reservation** per line (which holds stock
  for a limited time) and a **Shipment**.
