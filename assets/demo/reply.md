I wrote Dana's brief to `EXPLAIN.md`, next to the notes. It takes about 75 seconds to read, and the checker passes it with no errors.

**My recommendation differs from the team's.** The notes say "GO for Friday 12 June" because everything on the checklist is green. I recommend Tuesday 16 June instead:

- **The load test was far too small.** It ran 200 virtual users on staging-2, which has half of production's app servers. Last year's first holiday Saturday peaked at 4,800 concurrent checkout sessions. Those units aren't the same, but the gap is about 24 times. The summer timetable starts the day after a Friday cutover.
- **Rollback is slow.** It took 6 h 10 min in rehearsal, and checkout can't take payments while it runs. Kiosks can only buffer 40 transactions each.
- **Tuesday still meets the deadline.** Notice on the FareCore contract is due 19 June; missing it renews the contract for about 186k. Traffic is back to normal by Tuesday.

**What would flip it:** a load test at Saturday scale that passes before Thursday would make Friday fine. Because Tuesday leaves only 3 days of slack, the brief also suggests asking procurement now for the signed waiver, which also counts as notice.

**Left out:** smaller items that don't affect the date, such as the shared break-glass login, Apple Pay for the app, the flaky Skerry Point ethernet and the fee savings.

**Not in the notes, and listed under Coverage:**
- whether later summer weekends peak as high
- how concurrent sessions translate into requests per second against Brightpay's 600/s limit
- whether procurement can actually get the waiver
