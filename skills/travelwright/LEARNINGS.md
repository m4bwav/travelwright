# Learnings: travelwright

Lessons that save time or prevent a wrong plan. Owner-specific facts go in `TRAVELWRIGHT_HOME`, not here. Used by [SKILL.md](SKILL.md). Findings with sources are in [RESEARCH.md](RESEARCH.md), changes in [CHANGELOG.md](CHANGELOG.md), test runs in [TESTS.md](TESTS.md). Lessons that became steps, rules or code are in [LEARNINGS-ARCHIVE.md](LEARNINGS-ARCHIVE.md).

Entry shape: `### L-NNN · date · title (code)`, then Trigger, Hypothesis, Rule, Evidence, Scope, Status.

### L-025 · 2026-12-22 · Which official pages answer a script (`pages-that-answer`)

- Trigger: in one refresh the New York Senate, California's bill site and LegiScan refused every request (403), and uber.com answered 406 until the request carried an `Accept: text/html` header.
- Hypothesis: the first three block programs on purpose. Uber's server only negotiates the content type, and a bare client sends none.
- Rule: read state car-seat law in the table of the Insurance Institute for Highway Safety, New York's statute at newyork.public.law and federal rules at ecfr.gov. Send an `Accept` header to uber.com. Leave a page that refuses, and use another source.
- Evidence: [RESEARCH.md](RESEARCH.md), R-20261222-1, search plan.
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-22

### L-024 · 2026-12-22 · An exception to a ban expires on its own (`exception-has-its-own-date`)

- Trigger: the notes said that hemp products are the exception to the federal cannabis ban. The ban was a dated claim, the exception was not, and since 2026-12-11 it is wrong for most hemp gummies, drinks and many CBD oils.
- Hypothesis: a refresh re-checks what is listed as a claim. A half-sentence behind "except" is read as part of the rule and never looked up again.
- Rule: give every exception that lets a traveller pack something its own entry in `volatile_claims`, with its own source and date.
- Evidence: [RESEARCH.md](RESEARCH.md), R-20261222-1, hemp.
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-22

### L-021 · 2026-12-12 · Hotel booking pages are heavy (`booking-pages-are-heavy`)

- Trigger: one hotel-chain page snapshot ran about 15K tokens.
- Hypothesis: the page carries every rate, picture text and script of the chain, and a snapshot returns all of it.
- Rule: Do dated rate lookups in a subagent that returns only the fields, with a read-only brief (dates and guest counts only, no sign-in, stop at the price), and use snapshot find or filter. One chain's booking engine errored twice and another put up a human check: report the price as not read; do not fill it from an aggregator.
- Evidence: one planning session with seven hotels, 2026-12-12.
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-12

### L-011 · 2026-11-27 · Where flight status can be read (`flight-status-route`)

- Trigger: day-of flight status was needed and two of the well-known sites refused the request.
- Hypothesis: they block programs, and the FAA page builds its text in the browser.
- Rule: for day-of flight status, FlightStats tracker pages (`flightstats.com/v2/flight-tracker/<AA>/<num>?year=&month=&date=`) load through WebFetch and give status, gates and estimates. FlightAware and Flightradar24 return 403, and nasstatus.faa.gov is a JavaScript shell with no text. FlightStats airport-conditions pages run ~18K tokens each, so fetch them in a subagent that returns only the delay level and weather. "On time" a day ahead means nothing; gates moved twice on the travel day, so recheck within a few hours of departure.
- Evidence: checked 2026-11-27 on the day of a flight.
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-11-27
