# Incident INC-2291: available stock higher than what's on the shelf

**Suggested time box: 40 minutes**

The warehouse team says `wh-east` has 50 gadgets on the shelf, but
`GET /inventory/sku-gadget/wh-east/available` reported **70** for most of
yesterday afternoon. Nothing was received into stock and no orders were
cancelled. A partner integration went live yesterday and started placing
orders through the public API.

Find out how availability ended up above on-hand stock, fix it, and make sure
it can't happen again. Assume the partner's client will keep sending whatever
it sent yesterday until they ship a fix on their side.
