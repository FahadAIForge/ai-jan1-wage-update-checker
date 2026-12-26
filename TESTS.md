# AI Jan 1 Wage Update Checker — live tests

Workflow `WageUp25`, active=1, 16 elements (15 functional
nodes + README sticky note), Daily Schedule (07:00, labelled
demo roster) + roster webhook POST
`/jan1-wage-update-checker` (tested on localhost
`http://localhost:5678/webhook/jan1-wage-update-checker`).
Built Fri 2026-12-25 morning per preview sent night of
24 Dec (silence = build, Fahad's standing order); NOT
published to LinkedIn/GitHub — tonight's 21:00 PST run does
that (repo `ai-jan1-wage-update-checker`, DM "WAGEUP", single
wide screenshot).
DB backup:
`~/workspace/n8n-stack/database.sqlite.bak-2026-12-25-wageup`
(consistent sqlite backup of the live `~/.n8n/database.sqlite`
taken before import).
Import method: `~/workspace/n8n/node_modules/.bin/n8n
import:workflow --input=wageup.json` with
`N8N_USER_FOLDER=/home/hatch` (CLI deactivated it — known
issue; plain `n8n` is NOT on PATH, use the local binary full
path), then `n8n publish:workflow --id=WageUp25`; active=1
verified in DB, webhook live on localhost (T2/T3/T4 HTTP
200). Stack at session start: localhost 000, tunnel 404;
foreground `repair.sh` restored localhost HTTP 200, public
tunnel stayed 404 all morning (session egress restriction,
same as 24 Dec) — public verification NOT done; the 20:15
PST prep run must re-check it. Merge Employees has 5
separate inputs (RAISE_NEEDED / NO_CHANGE / EXEMPT_RISK /
UNKNOWN / fallback) and Merge Results 2 (AI branch /
deterministic) from the start (19 Dec merge lesson). All
Code-node JS syntax-checked in node before import, and the
full deterministic chain (Validate → Check → Totals, plus
Report/Log/Parse-fallback) run offline in node for all five
fixtures and the schedule-demo path — exact, zero correction
to the preview fixtures. Fixtures also recomputed
independently in python (integer cents).

## Design decision (routing)

AI brief runs ONLY when a RAISE_NEEDED employee is present
(`brief_route: AI_BRIEF`). CLEAN rosters and
EXEMPT_RISK/UNKNOWN-only rosters take the deterministic
branch: `update_brief: null` plus a clear `next_step` line
naming exactly what to confirm. Overall verdict is still
REVIEW_NEEDED for exempt-risk/unknown-only rosters. This
keeps T2/T3/T4 deterministic-live-testable and T1/T5 the AI
tests, mirroring yesterday.

## Status: morning 2026-12-25 — T2/T3/T4 PASS live, T5 blocked by session egress, T1 not attempted — NO 5/5 claim in post text

T5 attempted live this morning (execution 425) returned HTTP
500 because the Groq call was denied by the morning session
egress policy (`403 policy_denied`,
`proactivity_read_only_preparation`, rule
`POST /openai/v1/chat/completions` — every deterministic node
before the AI node ran; same block as 22/23/24 Dec). Session
restriction, not a workflow fault: deterministic path exact
live (T2/T3/T4) and offline exact for T5/T1. Post text
therefore carries NO 5/5 claim — only the three live tests
that actually passed, plus a clearly-marked OPTIONAL 5/5
paragraph at the end of `post-text-wageup.txt` that prep may
enable ONLY if T5 and T1 both pass clean live. T1 was not
attempted live this morning (same known block; do not claim
it).

20:15 PST prep run MUST, before publishing:
1. Verify stack: plain curls only for localhost + public
   tunnel (never a monitoring command containing the literal
   pgrep patterns while a repair runs — AGENTS.md). Repair in
   foreground if down.
2. Re-run T5, wait 75s+, re-run T1 on the localhost webhook
   (`bash run-wageup-tests.sh T5`, sleep 75,
   `bash run-wageup-tests.sh T1` — run from the staged or
   project dir; keep both copies' responses in sync).
   Transient empty Groq output = retry that test once.
   Expect T5 (Ayesha + Eli + Grace): verdict REVIEW_NEEDED,
   brief_route AI_BRIEF, raise_needed 2, unknown 1,
   weekly $70.80, yearly $3,681.60; brief lists ONLY Ayesha
   ($16.90->$17.40, $20.00/week) and Eli ($13.73->$15.00,
   $50.80/week) on the raise list, Grace named only as
   unknown-city to confirm (no raise amount for her), totals
   $70.80/week and $3,681.60/year correct, confirm-rates /
   not-legal-advice line present, no invented numbers, no
   payroll-changed/compliant claim, ends with exactly
   "Draft for human review - payroll has not been changed
   and nobody has been messaged."
   Expect T1 (full demo roster): verdict REVIEW_NEEDED,
   brief_route AI_BRIEF, 7 employees, raise_needed 3
   (Ayesha $20.00/wk, Chen $19.20/wk, Eli $50.80/wk),
   weekly $90.00, yearly $4,680, no_change 2 (Bilal
   fast-food $20.00, Dana NYC $17.00), exempt_risk 1 (Farah
   gap $1,384, duties UNKNOWN), unknown 1 (Grace city
   missing); brief grounded as above — Bilal/Dana not on
   raise list, Farah/Grace confirm items only.
3. ONLY if both pass clean, enable the OPTIONAL 5/5 paragraph
   in `post-text-wageup.txt` exactly as its marker instructs
   (delete the "Live tests on the real webhook so far:"
   paragraph and the whole optional block, insert the 5/5
   paragraph), in BOTH staged and project copies. If either
   brief is flawed (invented number, wrong person on raise
   list, raise amount for Grace/Farah, payroll-changed or
   compliant claim, missing human-review line), do NOT
   enable it — update the live-tests paragraph honestly to
   match actual results instead. Never claim a test that did
   not pass.
4. Public webhook re-verify with the no-AI T2 payload if the
   tunnel is back
   (`WAGEUP_URL=https://chuck-jumbo-compress.ngrok-free.dev/webhook/jan1-wage-update-checker bash run-wageup-tests.sh T2`);
   log honestly either way. Note: that overwrites the T2
   response file — copy it back / re-run localhost T2 after,
   or record the public result here from the console output.
5. Screenshot: single wide white/light editor shot,
   tight-cropped 2922x1080, saved as `wageup-wide-1080.jpg`
   in BOTH
   `~/workspace/linkedin/staged/2026-12-25-jan1-wage-update-checker/`
   and `~/workspace/projects/ai-jan1-wage-update-checker/`,
   eye-checked (all 16 elements readable, tight readable
   crop, no UI chrome, no error badges). Editor: cloud
   browser only (browser="cloud"), never Fahad's device
   browser, no PDF page-save. Do not publish without it.
6. Report only if flaw/risk; otherwise leave the 21:00 PST
   publish run to post + create the GitHub repo.

## Fixtures

Preview fixtures exact, zero correction, recomputed in
python and in the workflow's own Code-node JS 2026-12-25
before import (see build-wageup.py docstring): Ayesha
RAISE_NEEDED $0.50/h $20.00/wk $1,040/yr; Bilal NO_CHANGE
(industry $20.00 wins); Chen RAISE_NEEDED $0.60/h $19.20/wk
$998.40/yr; Dana NO_CHANGE (NYC raise zero); Eli
RAISE_NEEDED $1.27/h $50.80/wk $2,641.60/yr; raise totals 3
people $90.00/wk $4,680/yr exact; Farah EXEMPT_RISK gap
$1,384 (above $70,304, below $72,384), duties UNKNOWN; Grace
UNKNOWN (city missing).
T2 no-change traps: Bilal + Dana, CLEAN, brief null, no AI.
T3 exempt threshold: Farah $71,000 EXEMPT_RISK gap $1,384 +
Hana exactly $72,384 NO_CHANGE on salary (duties UNKNOWN
flagged, not a full clearance), REVIEW_NEEDED, deterministic
brief null + next-step line, exempt_gap_total $1,384, raise
totals $0. T4 unknown: Grace city missing + Ivan industry
missing, both UNKNOWN, REVIEW_NEEDED, deterministic brief
null, totals exclude unknowns (weekly/yearly $0). T5 AI
brief focus: Ayesha + Eli + Grace, REVIEW_NEEDED, AI_BRIEF,
weekly $70.80, yearly $3,681.60, unknown 1.

## Results (2026-12-25, PST, localhost webhook)

| Test | Time | HTTP | Result |
|---|---|---|---|
| T2 no-change traps (no AI) | 07:59:12, 1s | 200 | PASS live: CLEAN, DETERMINISTIC, no_change 2 (Bilal $20.00 industry, Dana $17.00 NYC local), weekly $0, brief null. No AI branch. |
| T3 exempt threshold (no AI) | 07:59:13, <1s | 200 | PASS live: REVIEW_NEEDED, DETERMINISTIC, Farah EXEMPT_RISK gap $1,384, Hana exactly $72,384 NO_CHANGE (duties UNKNOWN), exempt_gap_total $1,384, raise $0, brief null + next-step line. No AI branch. |
| T4 unknown city/industry (no AI) | 07:59:13, <1s | 200 | PASS live: REVIEW_NEEDED, DETERMINISTIC, unknown 2 (Grace city, Ivan industry), weekly/yearly $0 (excluded, never guessed), brief null + next-step line. No AI branch. |
| T5 AI brief focus (AI) | 07:59:14, 2s | 500 | BLOCKED by session egress (exec 425, Groq 403 policy_denied, proactivity_read_only_preparation) — deterministic nodes exact offline; prep re-run required. Not claimed. |
| T1 full demo roster (AI) | — | — | NOT attempted live (same known egress block); offline exact (weekly $90.00, yearly $4,680, 3/2/1/1). Prep run required. Not claimed. |

## Prep run results (2026-12-25 20:11-20:16 PST)

Stack verified with plain curls: localhost:5678 HTTP 200,
public tunnel https://chuck-jumbo-compress.ngrok-free.dev
HTTP 200 (no repair needed).

- T5 attempt 1 live localhost 20:12:25 PST: HTTP 200 in 4s,
  deterministic exact (REVIEW_NEEDED, AI_BRIEF, 2 raises
  Ayesha $20.00/wk + Eli $50.80/wk, $70.80/wk, $3,681.60/yr,
  Grace UNKNOWN), BUT brief mislabelled Grace's confirm item
  with an exempt-risk/duties parenthetical — not clean, not
  claimed as the passing brief.
- T1 live localhost 20:14:05 PST (after 75s+): HTTP 200 in
  3s, PASS clean: REVIEW_NEEDED, AI_BRIEF, 7 employees,
  3 raise (Ayesha $20.00, Chen $19.20, Eli $50.80) / 2
  no-change (Bilal $20 fast-food, Dana $17 NYC, neither on
  raise list) / 1 exempt-risk (Farah gap $1,384, duties
  UNKNOWN) / 1 unknown (Grace), $90.00/wk, $4,680/yr;
  brief exact, Farah/Grace confirm-only, confirm-rates /
  not-legal-advice present, ends with human-review line.
- T5 retry live localhost 20:15:34 PST (after 75s+): HTTP
  200 in 2s, PASS clean: same exact totals; brief lists ONLY
  Ayesha ($17.40, $20.00/wk) and Eli ($15.00, $50.80/wk),
  Grace confirm-city only with no raise amount and no
  exempt label, totals $70.80/wk / $3,681.60/yr,
  confirm-rates / not-legal-advice present, no invented
  numbers, no payroll-changed/compliant claim, ends with
  exactly the human-review line.
- Public webhook T2 20:15:42 PST via tunnel: HTTP 200,
  CLEAN, DETERMINISTIC, Bilal/Dana NO_CHANGE, $0 totals,
  brief null — public path verified. Localhost T2 re-run
  immediately after to restore the localhost response file
  (HTTP 200, same result).
- 5/5 paragraph ENABLED in post-text-wageup.txt in BOTH
  staged and project copies (identical files); test response
  files synced to both copies.

Screenshot (prep, 2026-12-25 ~20:16-20:21 PST): cloud-browser
editor capture (light mode, WageUp25, Zoom to Fit, sidebar
collapsed, Production Checklist panel closed; browser max
1536x743, no viewport-resize available), tight canvas crop
1325x358 extracted from the browser snapshot, resized/padded
on sampled canvas background to wageup-wide-1080.jpg
2922x1080 (md5 3894b08470f0333b7bd0a059470769ff), saved in
BOTH staged and project dirs, eye-checked — all 16 elements
(15 nodes + green README sticky) readable in one wide frame,
no UI chrome, no error badges (red mark on Groq Chat Model
is its node icon). NOT published, NO GitHub repo — 21:00 PST
publish run posts post-text-wageup.txt (5/5 paragraph
enabled) + this image, CTA DM "WAGEUP", repo
ai-jan1-wage-update-checker.
