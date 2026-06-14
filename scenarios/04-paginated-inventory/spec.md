# Refactor: paginated inventory listing

**Suggested time box: 45 minutes**

We're planning to move the inventory repository off in-memory storage
onto a real database, and a real database won't want to return every
inventory record in one query once we have a lot of warehouses and skus.

Update `InventoryRepository` (and the shared repository interface, if you
think it needs to change) to support paginated listing, without breaking
any existing callers of `list_all()` or `list_by_sku()`.
