# HANDOFF: travelwright

State 2026-11-20: v0.4.1 released (0.4.0 real-Gmail parser fixes; 0.4.1 abroad-only checklist lines) and installed as travelwright@mark-local. Wiki live at https://github.com/m4bwav/travelwright/wiki, footer at 0.4.1. Repo is PUBLIC: run the leak test before every push.

- 2026-12-12: 0.5.0 on branch `road-trip-stops`, not merged, no PR, not released or installed: `tw.py stops`, drive legs in render, the cold-weather pool rule, references/road-trip.md, L-012 to L-023, R-20261212-1. Built in a cloud session without the private home, so the leak test was skipped there: run it with the full term list before merging. Also owed: eval A2 and the new trigger with a fresh tester; wiki Commands page and footer for 0.5.0.
- Public repo history restarts at one root commit (e6d6eaa). The old private history lives in PRIVATE m4bwav/travelwright-private-archive; never make it public or push to it. Local clone has it as remote `archive`.
- Gate tests on exit code and last line OK; never pipe into tail/head before a commit. Leak list includes common medicine names: say 'ADHD stimulants' in public files.
- Real trip data (raw Gmail output, trip.json, packing plan) lives only under ~/.travelwright/trips/; regression fixtures in the repo are synthetic.
- Next: more real layouts as they arrive (rides, rental cars: none in the first real run).
- Waits on Mark: nothing.
- Continue prompt: [plugin-backlog/ai-docs/plans/2026-11-20-travelwright-continue-prompt.md](../../plugin-backlog/ai-docs/plans/2026-11-20-travelwright-continue-prompt.md)
