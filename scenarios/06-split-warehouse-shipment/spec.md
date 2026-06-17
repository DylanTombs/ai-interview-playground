# Bug report: orders sometimes never get a shipment confirmation

**Suggested time box: 45 minutes**

Support says some orders show status `allocated` but the customer never
received a shipment confirmation. It seems to correlate with multi-line
orders — orders with more than one item. The team's understanding is that
"every allocated order gets exactly one shipment," but that doesn't seem
to be holding for some of these orders.

Find where the actual behavior diverges from that understanding, and fix
it (or, if you don't think a full fix fits in the time box, explain
precisely what a full fix would require and why).
