# Cleaning audit

The first verified build processed 340,249 raw rows. Status counts were 321,328 delivered, 10,128 refunded and 8,793 cancelled. There were 917 test rows and 102,224 UTC rows from legacy_pos.

Deduplicating by order ID and status removed 3,702 rows across all event types. This includes 3,477 delivered duplicates, 123 refund duplicates and 102 cancellation duplicates. App records take precedence, then earliest raw occurrence. A refund ID has the form O123-R, and removing the suffix links it to O123. All cleaned non-test refund records matched a delivered order. The cleaned delivery table contains 316,981 distinct orders.

City is taken from the store dimension after matching store ID. UTC records are shifted by 330 minutes before dates and hours are assigned. The 896 store-night calendar rows cover 16 enabled stores and 56 launch nights.

Issue counts overlap. For example, a duplicated row may also be UTC. The clean order count is derived from sequential cleaning rather than subtracting issue counts independently.

Record raw counts before any filtering. Note overlapping issues separately from sequential removals.

| Step | Detection query | Example | Affected rows | Before | Fix | After | Exceptions |
| --- | --- | --- | ---: | ---: | --- | ---: | --- |

## Reconciliation

Record the raw-to-delivered row balance, refund linkage and join cardinality checks.
