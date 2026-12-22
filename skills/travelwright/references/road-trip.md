# Road trips: picking the overnight stop

For a drive too long for one day. The agent finds candidates and reads the facts; `tw.py stops` does the clock arithmetic and rules out stops that cannot work. Find and compare only: booking stays with the user.

## Order of work

1. **Bookings and calendar first.** If a stay is already booked, there is nothing to pick. If nothing is booked, say which defaults you assumed (departure time, party size, room type, arrival deadline) at the top of the answer and carry on; do not stop to ask for each.
2. **Fix the deadline in the destination's time zone** ("dinner at 5:30 PM there") and work backwards. Driving east loses an hour at each zone line, so the same drive leaves an hour less on the second day.
3. **Fix what the stop is for, and make it fit the date.** A pool wanted on a cold night means an indoor pool: an outdoor pool does not count, heated or not, unless the user says it does. The same goes for anything seasonal (water parks, beaches, patios, rooftop bars).
4. **Candidates.** The stop does not have to be on the shortest route: a detour that adds under an hour in total can reach a much better stop. Long first day, short second day when the deadline is on day 2.
5. **Drive times.** Open the Google Maps directions page for each leg in a browser and read the time and miles (`tw.py stops` prints the links for legs still missing). Distance-calculator sites disagree with each other; do not use them.
6. **Each hotel, on its own site**, for the exact night:
   - Pool: indoor or outdoor, heated, hours on that weekday, open on that date (seasonal and holiday closures), children allowed. A pool inside a spa or athletic club often has an age rule or early closing. When two of the hotel's own pages disagree, say so and give the phone number.
   - Price: the rate for a room with the beds the party needs, and the total with taxes and mandatory resort or destination fees from the rate details page. Never compute the total yourself. In the US the first price shown must already hold every mandatory fee (16 CFR 464); taxes may come on top. "1 King or 2 Queen" style rooms do not guarantee the beds; price the room that does. Note parking, the cancellation deadline, the room's maximum occupancy and any minimum check-in age.
   - What is on that night: event pages are often last year's, so check the year on the page. Holiday dinner on site usually needs a reservation.
7. **Compare.** Write the plan file below and run `TW stops plan.json --md`. Report the stops that fit as a table, the ruled-out ones with the reason in a line each, and every flag still open. Mark what you could not read as not read; do not fill a gap from a booking aggregator.
8. **After the user picks**, add the stop to trip.json by hand: one `drive` item per day and one `stay`, then `TW render`.

## plan.json

```json
{
  "origin": {"name": "Denver, CO", "utc_offset": -6},
  "destination": {"name": "Nashville, TN", "utc_offset": -5, "arrive_by": "2027-03-20T17:30"},
  "depart": "2027-03-19T08:00",
  "direct": {"minutes": 980, "miles": 1160},
  "party": 5,
  "needs": {"pool": true, "kids": true, "outdoor_pool_ok": false},
  "expected_high_f": 52,
  "break_minutes_per_2h": 15, "earliest_start": "07:00", "max_day_minutes": 600,
  "candidates": [
    {"name": "Pinecrest Suites", "town": "Kansas City, MO", "utc_offset": -5,
     "leg1": {"minutes": 520, "miles": 605}, "leg2": {"minutes": 480, "miles": 555},
     "rate": 199, "total": 219, "parking": 28, "max_occupancy": 6, "bed_guaranteed": true, "min_check_in_age": 18,
     "pool": {"type": "indoor", "heated": true, "open_on_date": true, "kids": true, "closes": "22:00"},
     "url": "", "checked": "2027-03-01", "verified": true}
  ]
}
```

- Times are local wall-clock times. `utc_offset` is the place's offset in hours on the travel date (Central is -6 in winter, -5 in summer); `tz` (`"America/Chicago"`) works instead where Python has time-zone data, which a plain Windows install does not.
- `leg1` is origin to the stop, `leg2` the stop to the destination, in minutes as Google Maps shows them. A missing leg comes back under `to_check` with the link to open.
- `pool.type`: `indoor`, `outdoor`, `both`, `none`, or leave it out when the hotel's page does not say. `open_on_date` and `kids`: `true`, `false`, or leave out when not confirmed.
- `expected_high_f` (plan or candidate): the forecast high for the night, or the monthly normal when no forecast exists yet. With `needs.pool`, an outdoor-only pool is ruled out below 75 F, and from November to March when no high is given. `needs.outdoor_pool_ok: true` records that the user said an outdoor pool is fine.
- `total` is the hotel's own figure with taxes and fees; with only `rate`, the cost is flagged as before taxes.
- `verified`: set true only after checking the candidate's facts on the hotel's own page.
- Output: `arrive_stop` (departure plus leg 1 plus breaks, in the stop's zone), `leave_by` (deadline less leg 2 and breaks), minutes against the direct drive, cost with parking, `flags` to resolve and `ruled_out` reasons. Stops that fit come first, in the order given; the script does not pick one.
