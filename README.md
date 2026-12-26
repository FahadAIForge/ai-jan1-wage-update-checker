# AI Jan 1 Wage Update Checker

An n8n workflow that checks one staff roster against the
1 January 2027 minimum-wage update before the first January
payroll runs at last year's rates.

## The problem

The Jan 1 wage trap: the rate that applies is the **highest**
of federal, state, local and industry — and they do not all
move. In the demo roster, 3 of 7 staff need a raise totalling
**$90.00/week ($4,680/year)**, one exempt manager slips
**$1,384** under the new CA salary threshold, and one record
cannot be judged at all because her city is missing.

Rate table (2026 -> 1 Jan 2027):

- Federal **$7.25** unchanged
- CA **$16.90 -> $17.40**; CA fast-food industry **$20.00**
  unchanged (industry rate wins over the state rate)
- WA **$17.13 -> $17.73**
- MI **$13.73 -> $15.00**
- NY: New York City **$17.00** unchanged, rest of NY
  **$16.00** unchanged (no Jan 1 raise — inflation off-ramp)
- CA exempt salary threshold **$70,304 (2026) -> $72,384
  (2027)**; the duties test is separate and stays UNKNOWN

**Honest limit:** the built-in table is the demo subset
(federal + CA/WA/MI/NY + NYC local + CA fast-food). A real
deployment must load/confirm the full local-rate table for
its cities before payroll — this workflow does not claim
universal local coverage. City or industry missing =
**UNKNOWN**, never guessed, because a local or industry rate
could be higher. Payroll is never changed and nobody is
messaged. Not legal advice; confirm rates with the state
agency before payroll.

## How it works

Trigger: roster webhook `POST /jan1-wage-update-checker`
plus a daily Schedule Trigger (07:00) that runs the labelled
demo roster until a real HR/payroll feed is connected.

Input: `roster_label`, `effective_date`, `employees` —
employee id, name, state, city, industry, `current_rate`,
`hours_per_week`, `employment_type`
(`hourly` / `exempt_salaried`), `annual_salary`.

Deterministic Code decides in integer cents — AI never
touches the numbers:

- **RAISE_NEEDED** — current rate below the highest
  applicable 1 Jan 2027 rate, with shortfall per hour, week
  and year
- **NO_CHANGE** — already meets the applicable rate (including
  zero-raise traps: CA fast-food $20.00 industry rate, NYC
  $17.00), or exempt salary meets the 2027 threshold
  (duties test still UNKNOWN)
- **EXEMPT_RISK** — exempt salary below the 2027 threshold,
  exact gap named
- **UNKNOWN** — city/industry/state/rate missing, never
  guessed, excluded from raise totals

Overall verdict **REVIEW_NEEDED** when anyone is
raise/exempt-risk/unknown, else **CLEAN**. The AI (Groq) only
drafts the owner update-list brief when a raise is needed,
only from the verified numbers; exempt-risk/unknown-only
rosters get the deterministic report with `update_brief:
null` and a clear next-step line. No Gmail/Sheets nodes.

## Demo roster (Fri 25 Dec 2026, effective 1 Jan 2027)

| Employee | Current | Required | Status |
|---|---|---|---|
| Ayesha, CA Fresno retail, 40h | $16.90 | $17.40 | RAISE_NEEDED $0.50/h, $20.00/wk, $1,040/yr |
| Bilal, CA Fresno fast_food, 40h | $20.00 | $20.00 industry | NO_CHANGE |
| Chen, WA Spokane retail, 32h | $17.13 | $17.73 | RAISE_NEEDED $0.60/h, $19.20/wk, $998.40/yr |
| Dana, NY New York City retail, 40h | $17.00 | $17.00 local | NO_CHANGE (raise zero) |
| Eli, MI Grand Rapids retail, 40h | $13.73 | $15.00 | RAISE_NEEDED $1.27/h, $50.80/wk, $2,641.60/yr |
| Farah, CA exempt manager | $71,000/yr | $72,384 threshold | EXEMPT_RISK, gap $1,384, duties UNKNOWN |
| Grace, CA city missing, retail, 40h | $16.90 | UNKNOWN | UNKNOWN |

Raise-needed totals: **3 people, $90.00/week, $4,680/year**
exact.

## Run it

Import `wageup.json` into n8n (workflow `WageUp25`), publish
it, then:

```bash
bash run-wageup-tests.sh        # T2 T3 T4 T5, 75s gap, T1
WAGEUP_URL=https://your-n8n/webhook/jan1-wage-update-checker bash run-wageup-tests.sh T1
```

See `TESTS.md` for fixtures and live results.
