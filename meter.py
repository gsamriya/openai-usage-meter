"""Usage meter for idempotent, out-of-order usage events."""

DAY = 86400


class Meter:
    def __init__(self, limits, tz_offsets=None):
        self.limits = dict(limits)
        self.tz_offsets = dict(tz_offsets or {})
        self.totals = {}
        self._events = {}
        self._alerted = {}
        self._events_by_customer = {}

    def _day_for(self, customer, ts):
        return (ts + self.tz_offsets.get(customer, 0)) // DAY

    def record(self, event):
        """Record an event and return any newly triggered threshold alerts."""
        event_id = event["id"]
        customer = event["customer"]
        units = event["units"]
        ts = event["ts"]

        if not isinstance(units, int) or units <= 0:
            raise ValueError("units must be a positive integer")

        snapshot = (customer, units, ts)
        if event_id in self._events:
            if self._events[event_id] != snapshot:
                raise ValueError("event id was already used with different content")
            return []

        day = self._day_for(customer, ts)
        key = (customer, day)
        new_total = self.totals.get(key, 0) + units

        # Commit only after validation and duplicate checks have succeeded.
        self._events[event_id] = snapshot
        self.totals[key] = new_total
        self._events_by_customer.setdefault(customer, []).append((ts, units))

        limit = self.limits.get(customer)
        if limit is None:
            return []

        already_alerted = self._alerted.setdefault(key, set())
        alerts = []
        for threshold in (80, 100):
            if new_total * 100 >= limit * threshold and threshold not in already_alerted:
                already_alerted.add(threshold)
                alerts.append({"customer": customer, "day": day, "threshold": threshold})
        return alerts

    def used(self, customer, day):
        return self.totals.get((customer, day), 0)

    def report(self, day):
        """Return one sorted usage row for every known or configured customer."""
        customers = set(self.limits)
        customers.update(
            customer for customer, recorded_day in self.totals
            if recorded_day == day
        )
        rows = []
        for customer in sorted(customers):
            used = self.used(customer, day)
            limit = self.limits.get(customer)
            percent = None if limit is None else (used * 100) // limit
            rows.append({
                "customer": customer,
                "used": used,
                "limit": limit,
                "percent": percent,
            })
        return rows

    def used_window(self, customer, now):
        """Return usage in the trailing 24 hours: (now - DAY, now]."""
        cutoff = now - DAY
        return sum(
            units for ts, units in self._events_by_customer.get(customer, ())
            if cutoff < ts <= now
        )
