# Tests: travelwright

Runs that prove [SKILL.md](SKILL.md) and `tw.py` work. Findings: [RESEARCH.md](RESEARCH.md). Changes: [CHANGELOG.md](CHANGELOG.md). Lessons: [LEARNINGS.md](LEARNINGS.md), older ones in [LEARNINGS-ARCHIVE.md](LEARNINGS-ARCHIVE.md).

- Unit and leak: `TRAVELWRIGHT_HOME=<private home> python -m unittest discover -s tests` from the repo root. 32 tests (extract, dates, events, render, drive trip, stops, CLI round trips, leak). The leak test skips with a warning when the variable is unset.
- Evals: [evals/evals.json](evals/evals.json): 6 triggers, 5 decoys, 2 action cases and 1 outcome case: A1 on the fixture emails (made-up Denver trip), A2 on fixtures/stops.json (made-up drive), A3 on what may be packed and a car seat for a ride.
  - 2026-11-20, A1 with the skill, run 1 (fresh tester agent): PASS. 4 items (flights 04-10 and 04-12, stay 55512345, paid ride), deals email skipped, birthday named, every line unverified, no late-arrival warning, nothing written in the repo.
  - 2026-11-20, A1 with the skill, run 2: PASS. 4 items, deals email skipped, Apr 11 birthday named, lines unverified, no late-arrival warning, nothing in the repo.
  - 2026-11-20, A1 with the skill, run 3: PASS (with a bug). Same items and birthday; the agent checked each item against its email and set verified true (allowed by the skill). First render failed because tw.py did not create the output folder; fixed in 0.1.3 (extract and render make the folder; CLI round-trip test covers it).
  - 2026-11-20, A1 baseline without the skill: hand-written checklist with the same bookings, birthday and gaps, but no trip.json, no structured events, no tw.py. Verdict: the skill's added value is the structured trip.json and repeatable render; a capable model alone gets the content. Evidence point (trip.json) fails without the skill.
  - 2026-11-20, triggers and decoys (fresh tester, routing judged from the skill list): 5/5 triggers chose travelwright; 5/5 decoys did not (flight price, weather, Brooklyn history: none; nephew's birthday: family-tree; reschedule: schedule-manager).
  - 2026-12-12, 0.5.0: unit suite 28 run, 27 pass, leak test skipped (built in a cloud session without the private home). Owed: the leak test with the full term list before merging; A2 and the new trigger with a fresh tester agent.
  - 2026-12-22, 0.5.1: unit suite 32 of 32, the leak test with the full private term list included. That settles the leak test owed for 0.5.0. `tw.py stops` on the fixture gives the figures named in A2. Owed: A2, A3 and the road-trip trigger with a fresh tester.
