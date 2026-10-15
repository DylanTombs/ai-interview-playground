# Ticket FUL-318: duplicate orders from checkout retries

**Suggested time box: 45 minutes**

The checkout team retries `POST /orders` when a request times out on their
side. Some of those "timed out" requests had actually succeeded, so the
customer ends up with two (or three) allocated orders and twice the stock
held for them. Support has refunded a handful by hand this week.

Checkout already sends an `Idempotency-Key` header on every order request
(a UUID they generate once per checkout attempt and reuse on retries). We
just ignore it.

Make order creation safe to retry. Checkout's lead would like to know what
behaviour to expect in the edge cases, so write that down as well as
shipping the change.
