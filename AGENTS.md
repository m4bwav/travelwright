# AGENTS.md: travelwright

Agent plugin (one skill) that plans family trips from bookings in email, Drive and family-tree pages.

- Layout: `.claude-plugin/plugin.json`; `skills/travelwright/` (SKILL.md, references/trip-schema.md and road-trip.md, scripts/tw.py, evals/ with fixtures, evergreen files); `tests/`.
- Before committing: `python -m unittest discover -s tests` with `TRAVELWRIGHT_HOME` set to the private home, so the leak test runs with the full term list (it skips when the variable is unset).
- Public repo. Family names, medicines, addresses, bookings, confirmation codes and the route, dates and hotels of a real trip never go in a tracked file, ai-docs/ included; they live in the user's trips folder and `TRAVELWRIGHT_HOME`. Fixtures use made-up people and places.
- State and handoff: [ai-docs/HANDOFF.md](ai-docs/HANDOFF.md), log [ai-docs/log/](ai-docs/log/README.md), one file per event.
