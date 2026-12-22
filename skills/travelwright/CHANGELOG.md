# Changelog: travelwright

Changes to [SKILL.md](SKILL.md) and its companions, newest first. Findings are in [RESEARCH.md](RESEARCH.md), lessons in [LEARNINGS.md](LEARNINGS.md), test runs in [TESTS.md](TESTS.md).

## 0.5.2 (2026-12-22)

- `tw.py --help` says what each of its 4 commands does. It printed only the first line of the script's own text; the list was in the file all along.

## 0.5.1 (2026-12-22)
- Hemp THC gummies, THC drinks and full-spectrum CBD oil stay home: since 2026-12-11 most are controlled substances under federal law again. The notes still called hemp the exception (R-20261222-1, L-024).
- Uber Car Seat runs in seven areas instead of two. NYC app rides need no child restraint either, says the city. California tests the belt fit of children from 8 to 15 from 2027-01-01. State car-seat law is read from one table (IIHS).
- Abroad: the UK's ETA for each traveller, ETIAS not running yet. An ID up to two years past its date is accepted by TSA. US hotels must show the price with mandatory fees.
- `tw.py events` works without `--people` and lists Easter Sunday, Columbus Day and Veterans Day. A birthday on 29 February shows on the 28th in a common year.
- Record files in the evergreen shape: lessons that became rules moved to [LEARNINGS-ARCHIVE.md](LEARNINGS-ARCHIVE.md), evals in the standard list with one new outcome case (A3).

## 0.5.0 (2026-12-12)
- New `tw.py stops`: compares overnight stops on a multi-day drive from a plan.json. Works back from the arrival deadline in each place's time zone (arrival at the stop, latest time to leave it), minutes against the direct drive, cost with parking, flags to resolve, and Google Maps links for legs not read yet. `--md` prints a table.
- Fit the date (SKILL rule 5, L-012): with a pool wanted, an outdoor-only pool is ruled out below 75 F, or from November to March when no high is given, heated or not, unless the plan records that the user is fine with it. A closed pool or one that bars children is ruled out too.
- trip.json takes hand-written `drive` items; render prints them, adds road-trip lines and an "In the car" section, and no longer treats a no-flight road trip as abroad (L-023).
- New reference [references/road-trip.md](references/road-trip.md): order of work for picking the stop and the plan.json fields. Research R-20261212-1; learnings L-012 to L-023; fixture evals/fixtures/stops.json (made-up route) and 8 tests.

## 0.4.1 (2026-11-20)
- render shows the passport and controlled-medicine lines only for trips abroad (any flight code outside a list of large US airports, no flights, or `"abroad": true` in trip.json). The first real trip, a domestic one, printed them.

## 0.4.0 (2026-11-20)
- First run on real saved Gmail (2 bookings, 5 items). Fixed: stacked airline layouts (code, city, time, then the flight number alone on a line) gave wrong origin and destination; a hotel mail advertising "Car rental" was read as a car; stay dates written as a range ("15 Oct 2026 - 19 Oct 2026") and "Check in" with a space; addresses split over lines with map links between; 11-digit phone numbers; "is confirmed" trimmed from the stay name. Synthetic regression fixture evals/fixtures/emails-stacked.json and 3 tests.

## 0.3.1 (2026-11-20)
- UAE amphetamine medicines settled (R-20261120-5): Schedule II on the official list, allowed for the stay or one month at most with prescription and attested medical report; checklist line and test updated.

## 0.3.0 (2026-11-20)
- Documents and fees (R-20261120-4): checklist lines for REAL ID, the $45 TSA ConfirmID fee per adult without one, child ID rules and passport validity; SKILL step 5. Points and award booking ruled out of scope.
- UAE amphetamine salts: list still unreachable; plan now says get e-approval rather than declare at arrival.

## 0.2.0 (2026-11-20)
- Public release: README for new users (install, quick start, privacy), banner, marketplace.json for `/plugin marketplace add m4bwav/travelwright`, plugin metadata.
- History restarted at one root commit so no private test term from the early private history ships.

## 0.1.3 (2026-11-20)
- tw.py extract and render create the output folder (found in eval A1 run 3).
- Evals complete: A1 runs 2-3 PASS, no-skill baseline recorded, 5/5 triggers and 5/5 decoys route correctly.

## 0.1.2 (2026-11-20)
- UAE controlled-medicine rules verified (R-20261120-3): e-approval before travel or declare at arrival with prescription and medical report.
- Checklist and SKILL now flag amphetamine medicines to Japan as 'do not carry' and name the UAE permit route; new unit test.

## 0.1.1 (2026-11-20)
- First research refresh (R-20261120-2): Uber Car Seat is now a convertible seat (rear-facing possible), NYC taxi car-seat exemption confirmed, Japan amphetamine ban confirmed.

## 0.1.0 (2026-11-20)
- New skill: intake from email, Drive and the family tree, then a dated checklist.
- tw.py: `extract` (flights, stays, cars, rides from saved email JSON to trip.json), `events` (birthdays and US holidays inside the trip), `render` (checklist markdown).
- Evergreen layer: RESEARCH seed (car seats, TSA, cannabis and medicine rules, rideshare against rental, weather), LEARNINGS seeded with 10 lessons, TESTS and evals with a fixture email set.
