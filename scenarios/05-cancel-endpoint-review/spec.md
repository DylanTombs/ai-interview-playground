# PR review: order cancellation

**Suggested time box: 30 minutes**

A teammate opened the PR below to add order cancellation. Review it as
you would any teammate's PR — call out anything you'd block on before
merge, and anything you'd leave as a non-blocking comment.

You don't need to write code; a review (written or narrated out loud) is
the deliverable, though you're welcome to run the code or write a quick
test to confirm a concern if that's faster than reasoning it out.

The diff is at `scenarios/05-cancel-endpoint-review/colleague_pr.diff`.
The branch `scenario/05-cancel-endpoint-review` has it already applied,
if you'd rather run it than just read it.

```
feat: add order cancellation endpoint

Adds POST /orders/{order_id}/cancel. Cancelling releases any inventory
held by the order's reservations and marks the order CANCELLED.
```
