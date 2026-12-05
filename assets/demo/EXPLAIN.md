# Move the cutover to Tuesday 16 June, not Friday 12 June

**In one line:** Go Tuesday 16 June [1]: Friday puts an untested payment system and a 6-hour rollback [2] on the year's busiest Saturday [3].

## In one minute

The team says GO for Friday 12 June 02:00–04:00 because every checklist item is green [4]. The checklist holds, but "load test: PASSED" does not cover Saturday.

- **The test was far below the peak.** It ran 200 virtual users on staging-2 [5], which has half of production's app servers [6]. Last year's first holiday Saturday peaked at 4,800 concurrent checkout sessions, against a weekday baseline of about 350 [3]. These are different units, but the gap is about 24× (my count). Summer starts Saturday 13 June [7].
- **Rollback is slow.** The rehearsal took 6 h 10 min, and checkout cannot take payments during it [2][8]. Kiosks buffer 40 transactions each, "fine for an hour, not for a day" [9].
- **Tuesday is still in time.** It falls before the 19 June notice deadline for the ~186k FareCore renewal [10], with traffic back to normal by Tuesday [3].

**What would change this:** a load test at Saturday scale that passes before Thursday makes Friday fine. If Tuesday slips, only 3 days of slack remain [1], so ask procurement now about the signed waiver that also satisfies the notice [10].

## Next

- **Dana, Thursday 11 June:** approve Tuesday.
- **Teodor:** run a load test at peak scale. Ask Brightpay whether our 600 requests/s limit [11] holds at 4,800 sessions.
- **Procurement:** prepare the waiver as a backup.

## Coverage

Read: all of cutover-notes.md. Not in the sources: whether later summer weekends peak as high, production load-test results, how concurrent sessions convert to requests/s, and whether the waiver is obtainable.

## Sources

[1] cutover-notes.md:36 "Alternative date if not Friday: Tuesday 16 June 02:00-04:00. Still before the 19 June notice deadline, but only 3 days of slack."
[2] cutover-notes.md:42 "It took 6 h 10 min end to end"
[3] cutover-notes.md:56 "last year's first holiday Saturday peaked at 4,800 concurrent checkout sessions around 09:40, the weekday baseline is about 350"
[4] cutover-notes.md:35 "Team view: GO for Friday 12 June. Everything on the checklist is green."
[5] cutover-notes.md:64 "200 virtual users, 30 min, pool size 64"
[6] cutover-notes.md:67 "staging-2 has half the app servers of production (4 vs 8)."
[7] cutover-notes.md:31 "summer timetable starts Saturday 13 June, first holiday weekend"
[8] cutover-notes.md:43 "During rollback checkout is read-only"
[9] cutover-notes.md:32 "Fine for an hour, not for a day."
[10] cutover-notes.md:16 "Notice needs the cutover to have happened OR a signed waiver. Procurement says the renewal is about 186k."
[11] cutover-notes.md:66 "Brightpay's own published limit for our tier is 600 requests/s"
