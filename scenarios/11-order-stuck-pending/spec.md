# Bug report #4410: orders stuck in "pending"

**Suggested time box: 35 minutes**

Customer support's order lookup tool calls `GET /orders/{id}`. Every
order they look up shows `"status": "pending"`, even for orders that the
customer was told were confirmed, and the warehouse is already picking.

The checkout team says the `POST /orders` response they get back looks
right (`"allocated"`), so they think the bug is in the lookup endpoint.

Find and fix the root cause.
