# Bug report #4127: stock doesn't come back after a reservation expires

**Suggested time box: 45 minutes**

Several customers have reported that an item shows as unavailable (or
lower-than-expected quantity) at a warehouse well after they abandoned
their cart. Checkout holds stock for a limited window while a customer
completes an order; if they never finish, the hold is supposed to release
automatically and the stock should become available again.

Support pulled a few examples and confirmed:
- No order was ever completed for any of these customers.
- The warehouse's actual on-hand count, per the fulfillment team, hasn't
  changed.
- The `/inventory/{sku_id}/{warehouse_id}/available` endpoint keeps
  reporting a lower number than it should for a while after the hold
  should have expired.

Find the root cause and fix it. You don't have production log access —
work from the code and your own repro.
