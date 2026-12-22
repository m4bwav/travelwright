# Learnings archive: travelwright

Lessons that now live where they are read: in [SKILL.md](SKILL.md), in [references/road-trip.md](references/road-trip.md) or in the script. Active lessons are in [LEARNINGS.md](LEARNINGS.md). Findings: [RESEARCH.md](RESEARCH.md). Changes: [CHANGELOG.md](CHANGELOG.md). Test runs: [TESTS.md](TESTS.md).

### L-001 · 2026-11-20 · Read the bookings before planning (`bookings-before-plan`)

the user named a city, but the hotel in email was an hour away near the hosts. A plan written from the city name had to be redone. Read the bookings first.

- Status: promoted 2026-12-22: SKILL.md, order of work 1

### L-002 · 2026-11-20 · One Gmail query finds every booking (`gmail-booking-query`)

`(hotel OR reservation OR booking OR confirmation OR airbnb OR flight) (<city> OR <state> OR <airport codes>) newer_than:120d` found every booking. Confirmations were forwarded between partners, so search the forwarded copies too.

- Status: promoted 2026-12-22: SKILL.md, order of work 1

### L-003 · 2026-11-20 · Long airline mails go through the script (`long-flight-emails`)

airline emails run 80K+ characters. Pull fields with tw.py extract (or jq/python with `PYTHONIOENCODING=utf-8` on Windows) instead of reading them whole.

- Status: promoted 2026-12-22: SKILL.md, order of work 2

### L-004 · 2026-11-20 · Family facts are already on disk (`family-facts-on-disk`)

ages, birthdays, medicines, sensory and diet needs were already on the family tree pages. Read them before asking. A birthday and a holiday both fell inside the trip.

- Status: promoted 2026-12-22: SKILL.md, order of work 4

### L-005 · 2026-11-20 · Some medicines are for school days only (`school-only-meds`)

some medicines are taken only on school days; ask once or check the page, and leave them out of the packing list.

- Status: promoted 2026-12-22: SKILL.md, order of work 4

### L-006 · 2026-11-20 · Check what is already paid (`already-paid`)

the user had already paid for the airport ride. Check ride and transfer receipts before telling them to book one.

- Status: promoted 2026-12-22: SKILL.md, rule 4

### L-007 · 2026-11-20 · Car-seat rules follow the age on the travel date (`car-seat-age-at-travel`)

car-seat rules depend on the child's age on the travel date and on the destination state's law.

- Status: promoted 2026-12-22: SKILL.md, order of work 4

### L-008 · 2026-11-20 · No forecast that far out (`no-forecast-yet`)

five days out no real forecast turned up in search. Say so, give typical weather, point to weather.gov.

- Status: promoted 2026-12-22: SKILL.md, rule 2

### L-009 · 2026-11-20 · Work the cost out again after each new fact (`recompute-costs`)

the user wanted Uber against rental recomputed each time they gave a new fact. Show the arithmetic.

- Status: promoted 2026-12-22: SKILL.md, rule 3

### L-010 · 2026-11-20 · A ride receipt can name a hotel (`ride-with-hotel-name`)

a ride receipt naming a "Suites" hotel was read as a stay. Classify rides before stays unless the text has check-in or check-out.

- Status: promoted 2026-12-22: tw.py classifies rides before stays, with a test

### L-012 · 2026-12-12 · In cool weather a pool means an indoor pool (`outdoor-pool-cold`)

the user wanted a pool for a winter night; an outdoor-pool resort was offered as the top pick with "heat not confirmed" as a caveat, and the user threw it out at once. In cool weather a pool means an indoor pool. Rule outdoor-only stops out before ranking, heated or not, unless the user says an outdoor pool is fine. `tw.py stops` now does it (SKILL rule 5).

- Status: promoted 2026-12-22: SKILL.md, rule 5

### L-013 · 2026-12-12 · The stop need not be on the shortest route (`route-need-not-be-direct`)

the first shortlist kept to the shortest route; the user said the route did not have to be the most direct. A detour adding about 1 h 20 min in total reached the best stop. Compare total hours against the direct drive instead of filtering by route.

- Status: promoted 2026-12-22: references/road-trip.md, step 4

### L-014 · 2026-12-12 · Work back from the deadline in the destination's zone (`deadline-in-destination-zone`)

the arrival deadline was in a zone an hour ahead of the start, which took an hour off day 2. Work back from the deadline in the destination's zone; `tw.py stops` gives the latest time to leave the stop.

- Status: promoted 2026-12-22: references/road-trip.md, step 2

### L-015 · 2026-12-12 · Drive times come from Google Maps (`drive-times-from-maps`)

Google Maps directions pages (`google.com/maps/dir/<A>/<B>`) in the cloud browser gave consistent times and miles. The public OSRM demo router was refused by the sandbox proxy (403). Distance-calculator sites through WebFetch were slow, bot-checked or wrong (one was about 10 percent high).

- Status: promoted 2026-12-22: references/road-trip.md, step 5

### L-016 · 2026-12-12 · Nothing booked: state the defaults and carry on (`no-bookings-state-defaults`)

mail and calendar held nothing for the trip yet. State the defaults assumed (departure morning, party size, room type, deadline) at the top and carry on; the user corrects what is wrong.

- Status: promoted 2026-12-22: references/road-trip.md, step 1

### L-017 · 2026-12-12 · The nightly rate is not the total (`rate-is-not-the-total`)

taxes and mandatory resort or destination fees added 7 to 30 percent to the headline nightly rate on four hotels. Read the total on the rate details page and quote both; never compute it.

- Status: promoted 2026-12-22: references/road-trip.md, step 6

### L-018 · 2026-12-12 · The cheapest rate may not guarantee two beds (`beds-not-guaranteed`)

the cheapest "1 King or 2 Queen" rate did not guarantee two beds; the room that did cost more. Two-queen rooms slept 4 at most, so a party of 5 needs a suite or two rooms.

- Status: promoted 2026-12-22: references/road-trip.md, step 6

### L-019 · 2026-12-12 · Pool facts are on the hotel's own page (`pool-facts-on-own-page`)

"pool" on a listing said nothing about that night. One resort's water playground was unheated and shut from November to February; one hotel's pool sat in an athletic club that closed at 7 PM on some weekdays, with no holiday hours posted; one resort's own pages disagreed on whether children may use the indoor pool. "Heated" found only on third-party pages stays unverified. When the hotel's pages do not settle it, say so and give the phone number.

- Status: promoted 2026-12-22: references/road-trip.md, step 6

### L-020 · 2026-12-12 · Event pages are often last year's (`event-pages-check-the-year`)

holiday show times came from this year's tourism listing, but restaurant holiday hours turned up only in last year's news article. Check the year on the page; last year's hours are a lead, not a fact.

- Status: promoted 2026-12-22: references/road-trip.md, step 6

### L-022 · 2026-12-12 · Some hotels want the adult to be 21 (`check-in-age`)

a casino resort needed the adult checking in to be 21 or over. Note the minimum check-in age and the cancellation deadline with the price.

- Status: promoted 2026-12-22: references/road-trip.md, step 6

### L-023 · 2026-12-12 · A road trip is not a trip abroad (`drive-trip-not-abroad`)

render treated a trip with no flights as abroad and printed passport and flight ID lines for a road trip. Drive legs now make it domestic unless `abroad` is set.

- Status: promoted 2026-12-22: tw.py is_abroad, with a test
