# Change request: shorten reservation holds

**Suggested time box: 35 minutes**

Product wants to shorten reservation holds from **15 minutes to 10
minutes** to increase inventory turnover. Here's the relevant excerpt from
the current fulfillment design doc, for reference:

> **Reservation holds.** When an order is allocated, each line's stock is
> reserved at its chosen warehouse. Reservations currently expire after
> **15 minutes**, after which the hold is released and the stock becomes
> available again.

Implement the change.
