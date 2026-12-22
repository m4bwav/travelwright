# HANDOFF: travelwright

State 2026-12-22: 0.5.1. It holds 0.5.0 (`tw.py stops`, drive legs, the cold-weather pool rule), merged on 2026-12-12 without a release, and the refresh of 2026-12-22 (hemp and cannabis, car seats, entry permits, R-20261222-1). Repo is PUBLIC: run the leak test with `TRAVELWRIGHT_HOME` set before every push.

- Owed: evals A2, A3 and the road-trip trigger with a fresh tester.
- Next check 2027-01-05. Look first for the DEA Administrator's decision on marijuana, the lawsuit and any act of Congress on the hemp limit, and the start of ETIAS.
- Public repo history restarts at one root commit (e6d6eaa). The old private history lives in PRIVATE m4bwav/travelwright-private-archive; never make it public or push to it. Local clone has it as remote `archive`.
- Gate tests on exit code and last line OK; never pipe into tail/head before a commit. Leak list includes common medicine names: say 'ADHD stimulants' in public files.
- Real trip data (raw Gmail output, trip.json, packing plan) lives only under ~/.travelwright/trips/; regression fixtures in the repo are synthetic.
- Next: more real layouts as they arrive (rides, rental cars: none in the first real run).
- Waits on Mark: nothing.
- Continue prompt: [plugin-backlog/ai-docs/plans/2026-11-20-travelwright-continue-prompt.md](../../plugin-backlog/ai-docs/plans/2026-11-20-travelwright-continue-prompt.md)
