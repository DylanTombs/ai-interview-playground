# Performance: allocation is getting slow

**Suggested time box: 50 minutes**

`POST /orders` latency has crept up. The fulfillment team's dashboard
shows p95 latency for single-line orders climbing well past what's
acceptable on warehouses with a lot of reservation history, even though
order volume itself hasn't changed — it's reservation *history* that's
grown.

A seeding/benchmark script is provided at
`scenarios/03-allocation-latency/seed_and_bench.py`. Run it before and
after your change:

```bash
PYTHONPATH=. python scenarios/03-allocation-latency/seed_and_bench.py
```

**Target:** get p95 latency for allocating a single-line order under
**40ms**, with 300,000 existing active reservations spread across 5
warehouses, without changing what the endpoint returns or which warehouse
gets picked for a given allocation.
