# Implementation notes

## Approach

I kept the meter in-memory and kept time handling explicit: every operation uses the
`ts` passed with the event. The calendar day is calculated from that timestamp, so
events can be processed out of order without moving a customer's day forward or
backward.

I track accepted event IDs separately from the daily totals. The first event for an
ID is recorded. If the same ID arrives again with the same customer, units and
timestamp, it is treated as a retry and ignored. If any of those fields differ, I
raise `ValueError` before changing the totals or alert state.

I chose that definition because the ID identifies the event, while the other fields
describe what that event means. Reusing an ID for different usage should not silently
change the bill.

## Alerts

After adding a new event, I compare the updated total with the customer's limit.
The 80 and 100 percent checks use integer arithmetic (`used * 100 >= limit *
threshold`) so exact boundaries do not depend on floating-point rounding.

The meter remembers which thresholds have already been emitted for each customer
and day. This also handles late events: a late event updates its own day and can
produce an alert for that day, but it cannot repeat an alert already emitted there.

## Rolling window and day offsets

For `used_window`, I retain accepted event timestamps and sum events in the interval
`(now - 86400, now]`. An event exactly 24 hours old is excluded.

For customer-specific calendar days, I add that customer's configured offset before
dividing by the number of seconds in a day. Customers without an offset use UTC
boundaries.

## Tests

The original baseline, requirement and stretch tests should be run from the
assignment's `starter` directory. I would also check a limit of 1, an event exactly
at a day boundary, and a duplicate arriving after the alert it caused.

## At 10,000 events per second

This is an in-memory exercise solution, not a production ingestion service. At that
rate, I would partition the event stream by customer (or customer hash), use a
durable unique constraint on event ID for idempotency, and update the daily
aggregate and alert state atomically. The event-ID record, usage total and alert
outbox entry need to commit in the same transaction so retries or a process crash
cannot double-count usage or lose an alert.

I would also avoid scanning retained events for every rolling-window query. A
production version could maintain time buckets or an indexed event-time structure,
expire old buckets, and use a transactional outbox for alert delivery. This version
keeps the logic easy to inspect and test; it does not provide durable storage,
cross-process coordination or exactly-once delivery by itself.
