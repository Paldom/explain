# payment cutover - running notes (FareCore -> Brightpay)

(dumping everything here so it's in one place, sorry for the mess - Imre)

## where we are, wk 23

- Token migration: DONE. 412,880 saved cards re-tokenised, 0.3% failed (expired cards, expected).
- Refund flow on Brightpay: DONE, QA signed off Tuesday.
- Kiosk firmware 4.2 rolled to all 31 terminals. 29 confirmed, 2 at Skerry Point still pending a reboot, harbour staff will do it tonight.
- Finance reconciliation report: DONE, Odalys happy with the format. She wants the settlement file at 06:00 not 07:00, Brightpay says fine.
- Fraud rules ported. 3 rules could not be ported 1:1 (velocity rules), Brightpay equivalent is stricter, we accept.
- Load test: PASSED. p95 210 ms, 0 errors, 0 timeouts. See LT-3 in the appendix.
- Pen test: no highs. 2 mediums, both fixed and retested.
- Runbook v7 reviewed by on-call (Teodor, Mirela).
- Customer comms drafted, legal ok'd the wording Monday.
- Contract: old FareCore contract auto-renews 1 July for 12 months unless we give notice by 19 June. Notice needs the cutover to have happened OR a signed waiver. Procurement says the renewal is about 186k.

## what people keep asking

Q: can we do a partial cutover (web only, kiosks later)?
A: no - tokens live in one vault, both channels read it. It's all or nothing. We looked at this in April, see the vault design note.

Q: what happens to season passes?
A: nothing, passes are not payments, they sit in the entitlement service. Only renewals touch Brightpay.

Q: who is on call that weekend?
A: Teodor primary, Mirela secondary, me as escalation. Brightpay has a named engineer (Sanne) until Sunday 20:00.

## meeting 9 June (me, Teodor, Odalys, Petra from harbour ops)

- Petra: summer timetable starts Saturday 13 June, first holiday weekend, all six routes running, extra sailings to Skerry Point.
- Petra asked if kiosks work offline. They queue up to 40 transactions each and sync later. Fine for an hour, not for a day.
- Odalys: month-end is not affected, cutover mid-month is actually easier for her.
- Teodor wants the cutover window Friday 12 June 02:00-04:00, lowest traffic of the week.
- Team view: GO for Friday 12 June. Everything on the checklist is green.
- Alternative date if not Friday: Tuesday 16 June 02:00-04:00. Still before the 19 June notice deadline, but only 3 days of slack.
- Dana (VP Ops) decides Thursday 11 June. She wants one page.

## rollback

- Rollback = point checkout back at FareCore config + re-issue the tokens created on Brightpay since cutover.
- We rehearsed it once on staging-2 on 3 June. It took 6 h 10 min end to end, most of it token re-issue, which is sequential.
- During rollback checkout is read-only: people can look at sailings but cannot pay. Kiosks fall back to offline queue (40 tx each).
- Teodor thinks we can get it to ~4 h with a parallel re-issue script, not written yet.

## misc / parking lot

- Brightpay dashboard SSO is not set up, we log in with shared break-glass account for now. Ticket open.
- Apple Pay domain verification done for web, pending for the app (store review).
- The "pay later" pilot is NOT part of this, do not let it creep in.
- Skerry Point terminals 2 and 5 have flaky ethernet, unrelated, facilities ticket open since March.
- Brightpay fee is 1.1% + 0.08 vs FareCore 1.6% + 0.10. On last year's volume that is roughly 140k a year saved.

## pasted from #analytics (Ruxandra, 4 June)

> fyi for whoever sizes the summer infra: last year's first holiday Saturday peaked at 4,800 concurrent checkout sessions around 09:40, the weekday baseline is about 350. the Sunday was 3,900. it drops back to normal by Tuesday.

## appendix - test log

| id | date | env | config | result |
|---|---|---|---|---|
| LT-1 | 20 May | staging-1 | 50 virtual users, 10 min | failed, connection pool exhausted |
| LT-2 | 27 May | staging-2 | 100 virtual users, 20 min | passed, p95 340 ms |
| LT-3 | 2 June | staging-2 | 200 virtual users, 30 min, pool size 64 | passed, p95 210 ms, 0 errors |

- Brightpay's own published limit for our tier is 600 requests/s, we have not asked for a raise.
- staging-2 has half the app servers of production (4 vs 8).

## appendix - comms timeline

- T-24h banner on site
- T-0 maintenance page 02:00-04:00
- T+1h email to season pass holders only if something changed for them (nothing should)
