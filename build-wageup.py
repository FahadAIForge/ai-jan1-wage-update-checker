#!/usr/bin/env python3
"""Build the AI Jan 1 Wage Update Checker n8n workflow JSON.

Jan 1 wage trap: 3 of 7 demo staff need a raise on
1 Jan 2027 totalling $90.00/week ($4,680/year), one exempt
manager slips $1,384 under the new CA salary threshold, and
one record cannot be judged at all because her city is
missing. Trigger: jan1-wage-update-checker webhook POST (one
staff roster: employee, state, city, industry, current rate,
hours/week, hourly vs exempt salaried, annual salary) + a
daily Schedule Trigger that runs the labelled demo roster
until a real HR/payroll feed is connected. Deterministic
Code (integer cents) applies the highest applicable rate
among federal/state/local/industry from a built-in demo rate
table; shortfall per hour/week/year. City or industry
missing = UNKNOWN, never guessed (a local or industry rate
could be higher). AI (Groq) drafts ONLY the owner update-list
brief, only when a RAISE_NEEDED employee is present, only
from verified numbers; EXEMPT_RISK/UNKNOWN-only rosters get
the deterministic report with brief=null and a clear
next-step line. Payroll is never changed and nobody is
messaged. Not legal advice; confirm rates with the state
agency before payroll.

Rate table (2026 -> 1 Jan 2027, demo subset only - federal +
CA/WA/MI/NY + NYC local + CA fast-food; a real deployment
must load/confirm the full local-rate table for its cities
before payroll, no universal local coverage is claimed):
federal $7.25 unchanged; CA $16.90->$17.40, CA fast_food
industry $20.00 unchanged (industry wins); WA
$17.13->$17.73; MI $13.73->$15.00; NY New York City $17.00
unchanged, rest of NY $16.00 unchanged (no Jan 1 raise,
inflation off-ramp); CA exempt salary threshold $70,304
(2026) -> $72,384 (2027), duties test separate = UNKNOWN.

Demo fixtures (python-verified, exact): Ayesha CA Fresno
retail $16.90->17.40, 40h, $0.50/h, $20.00/wk, $1,040/yr
RAISE_NEEDED. Bilal CA Fresno fast_food $20.00 NO_CHANGE
(industry rate wins). Chen WA Spokane retail $17.13->17.73,
32h, $0.60/h, $19.20/wk, $998.40/yr RAISE_NEEDED. Dana NY
New York City $17.00 NO_CHANGE (raise zero). Eli MI Grand
Rapids retail $13.73->15.00, 40h, $1.27/h, $50.80/wk,
$2,641.60/yr RAISE_NEEDED. Raise-needed totals: 3 people,
$90.00/wk, $4,680/yr exact. Farah CA exempt salaried
manager $71,000: above 2026 threshold $70,304, $1,384 below
2027 threshold $72,384 = EXEMPT_RISK, duties test UNKNOWN.
Grace CA city missing (retail, $16.90, 40h) = UNKNOWN.
Verdicts per employee RAISE_NEEDED / NO_CHANGE /
EXEMPT_RISK / UNKNOWN; overall REVIEW_NEEDED when any
raise/exempt-risk/unknown, else CLEAN.
"""
import json
import uuid

WORKFLOW_ID = "WageUp25"
WORKFLOW_NAME = "AI Jan 1 Wage Update Checker"
WEBHOOK_PATH = "jan1-wage-update-checker"
GROQ_CREDENTIAL_ID = "7JX1ltl0qs1xrSEY"
WEBHOOK_ID = "d7a1c3e5-8f2b-4a6d-9c1e-5b3f7a9d2e46"


def nid():
    return str(uuid.uuid4())


VALIDATE_JS = """const body = $json.body || $json;
// Schedule Trigger runs carry no roster: fall back to the
// labelled demo roster so the daily run is runnable as-is. In
// live use the webhook forwards one staff roster from the
// HR/payroll system. City or industry missing is kept missing
// on purpose - the checker marks it UNKNOWN, never guesses,
// because a local or industry rate could be higher.
const DEMO = {
  roster_label: 'Demo staff roster - Fri 25 Dec 2026',
  effective_date: '2027-01-01',
  employees: [
    {employee_id: 'E1', name: 'Ayesha', state: 'CA', city: 'Fresno', industry: 'retail', current_rate: 16.90, hours_per_week: 40, employment_type: 'hourly', annual_salary: null},
    {employee_id: 'E2', name: 'Bilal', state: 'CA', city: 'Fresno', industry: 'fast_food', current_rate: 20.00, hours_per_week: 40, employment_type: 'hourly', annual_salary: null},
    {employee_id: 'E3', name: 'Chen', state: 'WA', city: 'Spokane', industry: 'retail', current_rate: 17.13, hours_per_week: 32, employment_type: 'hourly', annual_salary: null},
    {employee_id: 'E4', name: 'Dana', state: 'NY', city: 'New York City', industry: 'retail', current_rate: 17.00, hours_per_week: 40, employment_type: 'hourly', annual_salary: null},
    {employee_id: 'E5', name: 'Eli', state: 'MI', city: 'Grand Rapids', industry: 'retail', current_rate: 13.73, hours_per_week: 40, employment_type: 'hourly', annual_salary: null},
    {employee_id: 'E6', name: 'Farah', state: 'CA', city: 'Fresno', industry: 'retail', current_rate: null, hours_per_week: 40, employment_type: 'exempt_salaried', annual_salary: 71000},
    {employee_id: 'E7', name: 'Grace', state: 'CA', city: null, industry: 'retail', current_rate: 16.90, hours_per_week: 40, employment_type: 'hourly', annual_salary: null}
  ]
};
const hasEmployees = Array.isArray(body.employees);
const src = hasEmployees ? body : DEMO;
const roster_label = (src.roster_label || 'Staff roster').toString().trim();
const effective_date = (src.effective_date || '2027-01-01').toString().trim();
const source = hasEmployees ? 'webhook' : 'schedule-demo';
function norm(v) {
  if (v === null || v === undefined) return null;
  const s = v.toString().trim().toLowerCase().replace(/[\\s-]+/g, '_');
  return s === '' ? null : s;
}
function clean(v) {
  if (v === null || v === undefined) return null;
  const s = v.toString().trim();
  return s === '' ? null : s;
}
if (!src.employees.length) throw new Error('Invalid roster: employees must be a non-empty array');
return src.employees.map(function(x, i) {
  if (!x || !x.employee_id || !x.name) throw new Error('Invalid roster: employee #' + (i + 1) + ' needs employee_id and name');
  return {json: {
    seq: i, roster_label, effective_date, source,
    employee_id: x.employee_id.toString().trim(),
    name: x.name.toString().trim(),
    state: clean(x.state) ? clean(x.state).toUpperCase() : null,
    city: clean(x.city),
    industry: norm(x.industry),
    current_rate_cents: (typeof x.current_rate === 'number' && isFinite(x.current_rate)) ? Math.round(x.current_rate * 100) : null,
    hours_per_week: (typeof x.hours_per_week === 'number' && isFinite(x.hours_per_week) && x.hours_per_week > 0) ? x.hours_per_week : null,
    employment_type: norm(x.employment_type),
    annual_salary_cents: (typeof x.annual_salary === 'number' && isFinite(x.annual_salary)) ? Math.round(x.annual_salary * 100) : null
  }};
});
"""

CHECK_JS = """// Deterministic per-employee Jan 1 check - AI never touches
// this. Highest applicable rate wins among federal / state /
// local / industry, integer cents. Built-in table is the demo
// subset (federal + CA/WA/MI/NY + NYC local + CA fast-food);
// a real deployment must load/confirm the full local-rate
// table for its cities before payroll. City or industry
// missing = UNKNOWN, never guessed. Exempt salary threshold
// is only the salary half - the duties test stays UNKNOWN.
const FEDERAL = {y2026: 725, y2027: 725};
const STATE = {
  CA: {y2026: 1690, y2027: 1740},
  WA: {y2026: 1713, y2027: 1773},
  MI: {y2026: 1373, y2027: 1500},
  NY: {y2026: 1600, y2027: 1600}
};
const LOCAL = {
  'new_york_city': {label: 'New York City local', y2026: 1700, y2027: 1700}
};
const INDUSTRY = {
  'CA:fast_food': {label: 'CA fast-food industry', y2026: 2000, y2027: 2000}
};
const EXEMPT_THRESHOLD = {
  CA: {y2026: 7030400, y2027: 7238400}
};
function money(c) { return c === null || c === undefined ? 'UNKNOWN' : '$' + (c / 100).toFixed(2); }
function normCity(v) { return v ? v.toLowerCase().replace(/[\\s-]+/g, '_') : null; }
return $input.all().map(function(item) {
  const e = item.json;
  const flags = [];
  let status;
  let action_item = null;
  let applicable_2026_cents = null;
  let applicable_2027_cents = null;
  let rate_source = null;
  let shortfall_per_hour_cents = 0;
  let shortfall_per_week_cents = 0;
  let shortfall_per_year_cents = 0;
  let exempt_gap_cents = 0;
  let exempt_threshold_2027_cents = null;
  if (e.employment_type === 'exempt_salaried') {
    const th = e.state ? EXEMPT_THRESHOLD[e.state] : null;
    if (!th) {
      status = 'UNKNOWN';
      action_item = e.name + ': confirm the exempt salary threshold for state ' + (e.state || 'MISSING') + ' - the demo table only carries CA, so this is never guessed';
      flags.push(e.name + ' UNKNOWN - no exempt salary threshold in the demo table for state ' + (e.state || 'MISSING') + '; confirm with the state agency');
    } else if (e.annual_salary_cents === null) {
      status = 'UNKNOWN';
      action_item = e.name + ': add the annual salary - exempt status cannot be checked without it';
      flags.push(e.name + ' UNKNOWN - annual salary missing for an exempt salaried employee');
    } else {
      exempt_threshold_2027_cents = th.y2027;
      if (e.annual_salary_cents < th.y2027) {
        status = 'EXEMPT_RISK';
        exempt_gap_cents = th.y2027 - e.annual_salary_cents;
        action_item = e.name + ': exempt salary ' + money(e.annual_salary_cents) + ' is ' + money(exempt_gap_cents) + ' below the 1 Jan 2027 CA threshold ' + money(th.y2027) + ' (above the 2026 threshold ' + money(th.y2026) + ') - raise the salary, reclassify as non-exempt, or get advice before 1 Jan; duties test is separate and UNKNOWN here';
        flags.push(e.name + ' EXEMPT_RISK - salary ' + money(e.annual_salary_cents) + ' clears the 2026 CA threshold ' + money(th.y2026) + ' but is ' + money(exempt_gap_cents) + ' below the 2027 threshold ' + money(th.y2027) + '; duties test UNKNOWN (separate from the salary test)');
      } else {
        status = 'NO_CHANGE';
        flags.push(e.name + ' NO_CHANGE on salary - ' + money(e.annual_salary_cents) + ' meets the 1 Jan 2027 CA exempt salary threshold ' + money(th.y2027) + '; duties test is separate and UNKNOWN here, so this is not a full exempt-status clearance');
      }
    }
  } else if (e.employment_type !== 'hourly') {
    status = 'UNKNOWN';
    action_item = e.name + ': confirm employment_type (hourly or exempt_salaried) - it is missing or unrecognised, so no rate is guessed';
    flags.push(e.name + ' UNKNOWN - employment_type missing or unrecognised (' + (e.employment_type || 'MISSING') + ')');
  } else {
    const missing = [];
    if (!e.state) missing.push('state');
    if (!e.city) missing.push('city');
    if (!e.industry) missing.push('industry');
    if (e.current_rate_cents === null) missing.push('current_rate');
    if (e.hours_per_week === null) missing.push('hours_per_week');
    const stateRate = e.state ? STATE[e.state] : null;
    if (e.state && !stateRate) missing.push('state rate for ' + e.state + ' (not in demo table)');
    if (missing.length) {
      status = 'UNKNOWN';
      action_item = e.name + ': confirm ' + missing.join(' and ') + ' before 1 Jan - a local or industry rate could be higher than the state rate, so the required rate is never guessed and this employee is excluded from the raise totals until confirmed';
      flags.push(e.name + ' UNKNOWN - ' + missing.join(', ') + ' missing; a local or industry rate could be higher, so no required rate is guessed and nothing is added to the raise totals');
      if (stateRate && e.current_rate_cents !== null) {
        flags.push(e.name + ' known floor only: ' + e.state + ' state rate rises to ' + money(stateRate.y2027) + ' on 1 Jan 2027 vs current ' + money(e.current_rate_cents) + ' - the true required rate may be higher once the missing detail is confirmed');
      }
    } else {
      const local = LOCAL[normCity(e.city)] || null;
      const industry = INDUSTRY[e.state + ':' + e.industry] || null;
      const candidates = [
        {label: 'federal', y2026: FEDERAL.y2026, y2027: FEDERAL.y2027},
        {label: e.state + ' state', y2026: stateRate.y2026, y2027: stateRate.y2027}
      ];
      if (local) candidates.push(local);
      if (industry) candidates.push(industry);
      const winner = candidates.reduce(function(a, b) { return b.y2027 > a.y2027 ? b : a; });
      applicable_2027_cents = winner.y2027;
      applicable_2026_cents = Math.max.apply(null, candidates.map(function(c) { return c.y2026; }));
      rate_source = winner.label;
      if (e.current_rate_cents < applicable_2027_cents) {
        status = 'RAISE_NEEDED';
        shortfall_per_hour_cents = applicable_2027_cents - e.current_rate_cents;
        shortfall_per_week_cents = Math.round(shortfall_per_hour_cents * e.hours_per_week);
        shortfall_per_year_cents = shortfall_per_week_cents * 52;
        action_item = e.name + ': raise ' + money(e.current_rate_cents) + ' to ' + money(applicable_2027_cents) + ' (' + rate_source + ' rate) from 1 Jan 2027 - shortfall ' + money(shortfall_per_hour_cents) + '/hour, ' + money(shortfall_per_week_cents) + '/week at ' + e.hours_per_week + 'h, ' + money(shortfall_per_year_cents) + '/year';
        flags.push(e.name + ' RAISE_NEEDED - ' + money(e.current_rate_cents) + ' is below the 1 Jan 2027 ' + rate_source + ' rate ' + money(applicable_2027_cents) + ' (2026 applicable ' + money(applicable_2026_cents) + '); shortfall ' + money(shortfall_per_hour_cents) + '/hour, ' + money(shortfall_per_week_cents) + '/week, ' + money(shortfall_per_year_cents) + '/year');
      } else {
        status = 'NO_CHANGE';
        const why = applicable_2027_cents === applicable_2026_cents
          ? 'the applicable ' + rate_source + ' rate does not rise on 1 Jan 2027 (raise zero)'
          : 'current rate already meets the 1 Jan 2027 ' + rate_source + ' rate';
        flags.push(e.name + ' NO_CHANGE - ' + money(e.current_rate_cents) + ' vs 1 Jan 2027 applicable ' + money(applicable_2027_cents) + ' (' + rate_source + '); ' + why);
      }
    }
  }
  const line = e.name + ' (' + (e.state || '?') + (e.city ? ' ' + e.city : ' city MISSING')
    + ', ' + (e.industry || 'industry MISSING') + ', ' + (e.employment_type || 'type MISSING') + '): '
    + (e.employment_type === 'exempt_salaried'
      ? 'salary ' + money(e.annual_salary_cents) + (exempt_threshold_2027_cents ? ' vs 2027 threshold ' + money(exempt_threshold_2027_cents) : '')
      : money(e.current_rate_cents) + '/hour' + (applicable_2027_cents ? ' -> ' + money(applicable_2027_cents) + ' required' : ''))
    + ', ' + status
    + (status === 'RAISE_NEEDED' ? ' (' + money(shortfall_per_week_cents) + '/week)' : '');
  return {json: Object.assign({}, e, {
    status, flags, action_item, employee_line: line,
    applicable_2026_cents, applicable_2027_cents, rate_source,
    shortfall_per_hour_cents, shortfall_per_week_cents,
    shortfall_per_year_cents, exempt_gap_cents,
    exempt_threshold_2027_cents,
    current_rate: e.current_rate_cents === null ? null : e.current_rate_cents / 100,
    required_rate_2027: applicable_2027_cents === null ? null : applicable_2027_cents / 100,
    shortfall_per_hour: shortfall_per_hour_cents / 100,
    shortfall_per_week: shortfall_per_week_cents / 100,
    shortfall_per_year: shortfall_per_year_cents / 100,
    annual_salary: e.annual_salary_cents === null ? null : e.annual_salary_cents / 100,
    exempt_gap: exempt_gap_cents / 100
  })};
});
"""

TOTALS_JS = """const meta = $('Validate Roster').first().json;
// Merge Employees appends RAISE_NEEDED / NO_CHANGE /
// EXEMPT_RISK / UNKNOWN (+fallback). Dedupe by employee_id,
// restore roster order, then deterministic totals in integer
// cents. Unknowns are excluded from raise totals - never
// guessed. AI brief runs ONLY when a raise is needed;
// EXEMPT_RISK/UNKNOWN-only rosters return the deterministic
// report with brief=null and a clear next-step line.
const seen = {};
const employees = [];
$input.all().forEach(function(i) {
  const t = i.json;
  if (t && t.employee_id && !seen[t.employee_id]) { seen[t.employee_id] = true; employees.push(t); }
});
if (!employees.length) throw new Error('Wage check failed: no employees reached the report');
employees.sort(function(a, b) { return a.seq - b.seq; });
function money(c) { return '$' + (c / 100).toFixed(2); }
function sum(key) { return employees.reduce(function(s, t) { return s + (t[key] || 0); }, 0); }
function count(status) { return employees.filter(function(t) { return t.status === status; }).length; }
const weekly_c = sum('shortfall_per_week_cents');
const yearly_c = sum('shortfall_per_year_cents');
if (yearly_c !== weekly_c * 52) throw new Error('Wage check failed: yearly ' + yearly_c + ' != weekly x52 ' + (weekly_c * 52));
const exempt_gap_c = sum('exempt_gap_cents');
const raise = employees.filter(function(t) { return t.status === 'RAISE_NEEDED'; });
const review = employees.filter(function(t) { return t.status !== 'NO_CHANGE'; });
const verdict = review.length ? 'REVIEW_NEEDED' : 'CLEAN';
const brief_route = raise.length ? 'AI_BRIEF' : 'DETERMINISTIC';
const flags = [];
employees.forEach(function(t) { t.flags.forEach(function(f) { flags.push(f); }); });
const totals = {
  employees_total: employees.length,
  raise_needed_count: count('RAISE_NEEDED'),
  no_change_count: count('NO_CHANGE'),
  exempt_risk_count: count('EXEMPT_RISK'),
  unknown_count: count('UNKNOWN'),
  weekly_shortfall_total: weekly_c / 100,
  yearly_shortfall_total: yearly_c / 100,
  exempt_gap_total: exempt_gap_c / 100,
  effective_date: meta.effective_date
};
const raise_lines = raise.map(function(t) { return t.action_item; });
const other_action_lines = review.filter(function(t) { return t.status !== 'RAISE_NEEDED'; })
  .map(function(t) { return t.action_item; });
const action_lines = review.map(function(t) { return t.action_item; });
const brief_context = 'Roster: ' + meta.roster_label + '. Effective ' + meta.effective_date
  + '. ' + employees.length + ' employees checked. Raise needed: ' + totals.raise_needed_count
  + ' people, ' + money(weekly_c) + '/week, ' + money(yearly_c) + '/year total shortfall.'
  + ' No change: ' + totals.no_change_count + '. Exempt risk: ' + totals.exempt_risk_count
  + ' (salary gap total ' + money(exempt_gap_c) + ', duties test UNKNOWN). Unknown: '
  + totals.unknown_count + ' (excluded from raise totals, never guessed).'
  + ' Raise list (the ONLY people to raise): ' + (raise_lines.length ? raise_lines.join('; ') : 'none') + '.'
  + ' Confirm list (exempt-risk / unknown, do NOT put these on the raise list): '
  + (other_action_lines.length ? other_action_lines.join('; ') : 'none') + '.';
const next_step = verdict === 'CLEAN'
  ? 'No action needed for 1 Jan 2027 on this roster: every checked rate already meets the highest applicable federal/state/local/industry rate in the demo table. Confirm rates with the state agency before payroll - this is not legal advice.'
  : (raise.length
    ? 'Owner update list below. Payroll has not been changed and nobody has been messaged - confirm rates with the state agency, then update payroll before 1 Jan 2027. Not legal advice.'
    : 'Next step: no hourly raise is confirmed on this roster, but review is still needed - ' + other_action_lines.join('; ') + '. Payroll has not been changed and nobody has been messaged. Confirm rates and thresholds with the state agency before payroll. Not legal advice.');
return [{json: {
  roster_label: meta.roster_label, effective_date: meta.effective_date,
  source: meta.source, employees: employees,
  employee_lines: employees.map(function(t) { return t.employee_line; }),
  raise_lines: raise_lines, action_lines: action_lines,
  totals: totals, verdict: verdict, brief_route: brief_route,
  flags: flags, brief_context: brief_context,
  update_brief: null, next_step: next_step,
  note: verdict === 'REVIEW_NEEDED'
    ? 'Review needed before ' + meta.effective_date + ': ' + totals.raise_needed_count
      + ' raise(s) totalling ' + money(weekly_c) + '/week (' + money(yearly_c) + '/year), '
      + totals.exempt_risk_count + ' exempt-risk (gap ' + money(exempt_gap_c) + '), '
      + totals.unknown_count + ' unknown (excluded from totals, never guessed), '
      + totals.no_change_count + ' no-change. Payroll has not been changed and nobody has been messaged.'
    : 'Clean roster for ' + meta.effective_date + ': all ' + employees.length
      + ' employees already meet the highest applicable rate in the demo table. Payroll has not been changed and nobody has been messaged.'
}}];
"""

PARSE_JS = """// AI Agent output {output: '<json>'} for the flagged roster -
// recover the owner update-list brief and re-attach it to the
// checked roster. Every number always comes from Roster
// Totals Check, never the AI. The brief is for the owner to
// review - payroll is never changed, nobody is messaged.
const base = $('Roster Totals Check').first().json;
function textOf(raw) {
  if (typeof raw === 'string') return raw.trim();
  if (raw && typeof raw === 'object') return (raw.output || raw.text || raw.message || '').toString().trim();
  return '';
}
let raw = textOf($json.output);
raw = raw.replace(/```json/gi, '').replace(/```/g, '').trim();
let parsed = null;
try { parsed = JSON.parse(raw); } catch (e) {
  const m = raw.match(/\\{[\\s\\S]*\\}/);
  if (m) { try { parsed = JSON.parse(m[0]); } catch (e2) { parsed = null; } }
}
let draft = parsed && parsed.update_brief ? parsed.update_brief.toString().trim() : '';
const fallback = 'Owner update list for 1 Jan 2027: ' + base.raise_lines.join('; ')
  + '. Total shortfall $' + base.totals.weekly_shortfall_total.toFixed(2) + '/week ($'
  + base.totals.yearly_shortfall_total.toFixed(2) + '/year). '
  + (base.action_lines.length > base.raise_lines.length
    ? 'Also confirm: ' + base.action_lines.filter(function(l) { return base.raise_lines.indexOf(l) === -1; }).join('; ') + '. '
    : '')
  + 'Confirm rates with the state agency before payroll - not legal advice. '
  + 'Draft for human review - payroll has not been changed and nobody has been messaged.';
return {json: Object.assign({}, base, {update_brief: draft || fallback})};
"""

BUILD_REPORT_JS = """const d = $json;
function esc(v) {
  return (v === null || v === undefined ? '-' : v.toString())
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
function money(v) { return v === null || v === undefined ? 'UNKNOWN' : '$' + v.toFixed(2); }
const rows = d.employees.map(function(t) {
  return '<tr><td>' + esc(t.name) + '</td><td>' + esc(t.state || 'MISSING')
    + '</td><td>' + esc(t.city || 'MISSING') + '</td><td>' + esc(t.industry || 'MISSING')
    + '</td><td>' + esc(t.employment_type || 'MISSING') + '</td><td>'
    + (t.employment_type === 'exempt_salaried' ? money(t.annual_salary) + '/year' : money(t.current_rate) + '/hour')
    + '</td><td>' + (t.employment_type === 'exempt_salaried'
      ? (t.exempt_threshold_2027_cents ? money(t.exempt_threshold_2027_cents / 100) + ' threshold' : 'UNKNOWN')
      : money(t.required_rate_2027) + (t.rate_source ? ' (' + esc(t.rate_source) + ')' : ''))
    + '</td><td>' + esc(t.status) + '</td><td>'
    + (t.status === 'RAISE_NEEDED' ? money(t.shortfall_per_week) + '/week, ' + money(t.shortfall_per_year) + '/year'
      : t.status === 'EXEMPT_RISK' ? 'gap ' + money(t.exempt_gap) : '-')
    + '</td><td>' + esc(t.flags.join('; ') || '-') + '</td></tr>';
}).join('');
const t = d.totals;
const html = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Jan 1 Wage Update - ' + esc(d.roster_label) + '</title></head><body>'
  + '<h1>Jan 1 Wage Update Check</h1>'
  + '<p>' + esc(d.roster_label) + ' | Effective: ' + esc(d.effective_date) + ' | Verdict: ' + d.verdict + '</p>'
  + '<p><strong>' + t.raise_needed_count + ' raise(s) needed: ' + money(t.weekly_shortfall_total)
  + '/week (' + money(t.yearly_shortfall_total) + '/year). ' + t.no_change_count + ' no-change, '
  + t.exempt_risk_count + ' exempt-risk (gap ' + money(t.exempt_gap_total) + '), '
  + t.unknown_count + ' unknown (excluded from totals, never guessed).</strong></p>'
  + '<table border="1" cellpadding="6"><tr><th>Employee</th><th>State</th><th>City</th><th>Industry</th><th>Type</th><th>Current</th><th>Required 1 Jan 2027</th><th>Status</th><th>Shortfall</th><th>Flags</th></tr>' + rows + '</table>'
  + (d.update_brief ? '<p><em>' + esc(d.update_brief) + '</em></p>' : '<p><em>' + esc(d.next_step) + '</em></p>')
  + '<p><small>Deterministic code decides in integer cents: highest applicable rate wins among federal ($7.25 unchanged), state (CA $16.90 to $17.40, WA $17.13 to $17.73, MI $13.73 to $15.00, rest of NY $16.00 unchanged), local (New York City $17.00 unchanged, no Jan 1 raise) and industry (CA fast-food $20.00 unchanged, industry wins). CA exempt salary threshold $70,304 (2026) to $72,384 (2027); duties test separate and UNKNOWN. City or industry missing = UNKNOWN, never guessed. Built-in table is the demo subset (federal + CA/WA/MI/NY + NYC local + CA fast-food) - a real deployment must load/confirm the full local-rate table for its cities before payroll. AI only drafts the owner update-list brief from the verified numbers when a raise is needed. Payroll is never changed and nobody is messaged. Not legal advice; confirm rates with the state agency before payroll.</small></p>'
  + '</body></html>';
return [{json: Object.assign({}, d, {report_html: html})}];
"""

LOG_JS = """const d = $json;
return [{json: {
  logged: true,
  roster_label: d.roster_label,
  effective_date: d.effective_date,
  source: d.source,
  verdict: d.verdict,
  totals: d.totals,
  flags: d.flags,
  summary: 'Jan 1 wage update ' + d.roster_label + ': ' + d.verdict + ', '
    + d.totals.raise_needed_count + ' raise(s) $' + d.totals.weekly_shortfall_total
    + '/week ($' + d.totals.yearly_shortfall_total + '/year), '
    + d.totals.no_change_count + ' no-change, ' + d.totals.exempt_risk_count
    + ' exempt-risk (gap $' + d.totals.exempt_gap_total + '), '
    + d.totals.unknown_count + ' unknown.'
}}];
"""

DRAFT_PROMPT = (
    "={{ '<context>You draft a short owner update-list brief for one staff roster checked by deterministic code for the 1 Jan 2027 wage update - you did NOT decide any number, and you must never say payroll has been changed, anyone has been messaged, or the business is compliant. Use ONLY the verified numbers and lists given; never invent a number, person or fact that is not in the input. The raise list is the ONLY people to raise; exempt-risk and unknown people go on a separate confirm list, never on the raise list.</context>'"
    " + '<task>Return ONLY one JSON object, no markdown, no fences, no commentary, with flat keys: verdict, update_brief.</task>'"
    " + '<input>Verdict: ' + $json.verdict + ' | ' + $json.brief_context + '</input>'"
    " + '<rules>verdict must be exactly the verdict given. update_brief: under 140 words, plain and direct, addressed to the owner. List each raise-list person with their exact new rate and exact weekly shortfall, then the total weekly and yearly shortfall. Then name each confirm-list person only as a confirm item (exempt-risk salary gap with duties test unknown, or unknown detail to confirm) with no raise amount for them. Say to confirm rates with the state agency before payroll and that this is not legal advice. Never add a number or fact not in the input. End with exactly: Draft for human review - payroll has not been changed and nobody has been messaged.</rules>' }}"
)

STICKY = """## AI Jan 1 Wage Update Checker (demo roster - schedule runs labelled demo)
Jan 1 trap: 3 of 7 demo staff need a raise totalling $90.00/week ($4,680/year), one exempt manager slips $1,384 under the new CA threshold, one record is UNKNOWN because her city is missing. Roster Webhook POST /jan1-wage-update-checker ({roster_label, effective_date, employees:[{employee_id, name, state, city, industry, current_rate, hours_per_week, employment_type: hourly|exempt_salaried, annual_salary}]}) + daily Schedule (07:00, demo roster until a real HR/payroll feed is connected). Deterministic Code in integer cents: highest applicable rate wins among federal/state/local/industry. Table 2026 -> 1 Jan 2027: federal $7.25 unchanged; CA $16.90->$17.40, CA fast-food industry $20.00 unchanged (industry wins); WA $17.13->$17.73; MI $13.73->$15.00; NY New York City $17.00 unchanged, rest of NY $16.00 unchanged (no Jan 1 raise); CA exempt salary threshold $70,304->$72,384, duties test separate = UNKNOWN. City or industry missing = UNKNOWN, never guessed (local/industry rate could be higher), excluded from raise totals. Built-in table is the DEMO SUBSET (federal + CA/WA/MI/NY + NYC local + CA fast-food) - a real deployment must load/confirm the full local-rate table for its cities before payroll; no universal local coverage claimed. AI (Groq) drafts the owner update-list brief ONLY when a raise is needed, only from verified numbers; exempt-risk/unknown-only rosters get the deterministic report, brief=null. Payroll never changed, nobody messaged. Not legal advice; confirm rates with the state agency before payroll."""


def switch_rule(status, field="status"):
    return {
        "conditions": {
            "options": {"caseSensitive": True, "leftValue": "",
                        "typeValidation": "loose", "version": 2},
            "conditions": [{
                "id": str(uuid.uuid4()),
                "leftValue": "={{ $json." + field + " }}",
                "rightValue": status,
                "operator": {"type": "string", "operation": "equals"},
            }],
            "combinator": "and",
        },
        "renameOutput": True,
        "outputKey": status,
    }


def node(name, ntype, version, x, y, params, extra=None):
    n = {"id": nid(), "name": name, "type": ntype, "typeVersion": version,
         "position": [x, y], "parameters": params}
    if extra:
        n.update(extra)
    return n


def build():
    nodes = [
        node("README Note", "n8n-nodes-base.stickyNote", 1, 0, 0,
             {"color": 4, "content": STICKY, "height": 400, "width": 680}),
        node("Daily Schedule (07:00 demo)", "n8n-nodes-base.scheduleTrigger", 1.2, 0, 460,
             {"rule": {"interval": [{"field": "cronExpression",
                                     "expression": "0 7 * * *"}]}},
             {"notes": "Daily Jan 1 wage update check 07:00. Runs the labelled demo roster until a real HR/payroll feed is connected; live rosters arrive on the webhook."}),
        node("Roster Webhook", "n8n-nodes-base.webhook", 2, 0, 680,
             {"httpMethod": "POST", "options": {}, "path": WEBHOOK_PATH,
              "responseMode": "responseNode"},
             {"notes": "POST one staff roster here (JSON): {roster_label: 'Staff roster', effective_date: '2027-01-01', employees: [{employee_id: 'E1', name: 'Ayesha', state: 'CA', city: 'Fresno', industry: 'retail', current_rate: 16.90, hours_per_week: 40, employment_type: 'hourly', annual_salary: null}, ...]}. City or industry null = UNKNOWN, never guessed. Payroll is never changed and nobody is messaged.",
              "webhookId": WEBHOOK_ID}),
        node("Validate Roster", "n8n-nodes-base.code", 2, 280, 560,
             {"jsCode": VALIDATE_JS}),
        node("Check Jan 1 Rates", "n8n-nodes-base.code", 2, 520, 560,
             {"jsCode": CHECK_JS}),
        node("Route by Status", "n8n-nodes-base.switch", 3.2, 760, 560,
             {"mode": "rules",
              "rules": {"values": [switch_rule("RAISE_NEEDED"),
                                   switch_rule("NO_CHANGE"),
                                   switch_rule("EXEMPT_RISK"),
                                   switch_rule("UNKNOWN")]},
              "options": {"fallbackOutput": "extra",
                          "renameFallbackOutput": True,
                          "fallbackOutputKey": "UNKNOWN"}}),
        node("Merge Employees", "n8n-nodes-base.merge", 3, 1000, 560,
             {"mode": "append", "numberInputs": 5, "options": {}}),
        node("Roster Totals Check", "n8n-nodes-base.code", 2, 1240, 560,
             {"jsCode": TOTALS_JS}),
        node("Route by Verdict", "n8n-nodes-base.switch", 3.2, 1480, 560,
             {"mode": "rules",
              "rules": {"values": [switch_rule("DETERMINISTIC", "brief_route"),
                                   switch_rule("AI_BRIEF", "brief_route")]},
              "options": {"fallbackOutput": "extra",
                          "renameFallbackOutput": True,
                          "fallbackOutputKey": "AI_BRIEF"}}),
        node("AI Update-List Brief Draft", "@n8n/n8n-nodes-langchain.agent", 3.1, 1720, 300,
             {"promptType": "define", "text": DRAFT_PROMPT,
              "options": {"systemMessage": "You draft a short owner update-list brief for one flagged Jan 1 wage roster, only from the verified numbers and lists given. Raise list only for raises; exempt-risk/unknown people are confirm items only. Never say payroll was changed, anyone was messaged, or the business is compliant; never invent numbers. Return ONLY the JSON object - no markdown, no fences, no extra commentary."}}),
        node("Parse Brief", "n8n-nodes-base.code", 2, 1960, 300,
             {"jsCode": PARSE_JS, "mode": "runOnceForEachItem"}),
        node("Merge Results", "n8n-nodes-base.merge", 3, 2200, 560,
             {"mode": "append", "numberInputs": 2, "options": {}}),
        node("Build Wage Report", "n8n-nodes-base.code", 2, 2440, 560,
             {"jsCode": BUILD_REPORT_JS}),
        node("Respond — Wage Update", "n8n-nodes-base.respondToWebhook", 1.1, 2680, 560,
             {"respondWith": "text",
              "responseBody": "={{ JSON.stringify($json) }}",
              "options": {"responseHeaders": {"entries": [
                  {"name": "Content-Type", "value": "application/json; charset=utf-8"}]}}}),
        node("Log Run Summary", "n8n-nodes-base.code", 2, 2920, 560,
             {"jsCode": LOG_JS}),
        node("Groq Chat Model", "@n8n/n8n-nodes-langchain.lmChatGroq", 1, 1720, 60,
             {"model": "openai/gpt-oss-120b",
              "options": {"temperature": 0.3, "maxTokensToSample": 8000}},
             {"credentials": {"groqApi": {"id": GROQ_CREDENTIAL_ID, "name": "Groq account"}}}),
    ]

    connections = {}
    for src, dst, inp in [
        ("Daily Schedule (07:00 demo)", "Validate Roster", 0),
        ("Roster Webhook", "Validate Roster", 0),
        ("Validate Roster", "Check Jan 1 Rates", 0),
        ("Check Jan 1 Rates", "Route by Status", 0),
        ("Merge Employees", "Roster Totals Check", 0),
        ("Roster Totals Check", "Route by Verdict", 0),
        ("AI Update-List Brief Draft", "Parse Brief", 0),
        ("Parse Brief", "Merge Results", 0),
        ("Merge Results", "Build Wage Report", 0),
        ("Build Wage Report", "Respond — Wage Update", 0),
        ("Respond — Wage Update", "Log Run Summary", 0),
    ]:
        connections.setdefault(src, {"main": [[]]})
        connections[src]["main"][0].append({"index": inp, "node": dst, "type": "main"})
    connections["Route by Status"] = {"main": [
        [{"index": i, "node": "Merge Employees", "type": "main"}] for i in range(5)
    ]}
    # DETERMINISTIC (CLEAN, or EXEMPT_RISK/UNKNOWN-only) skips
    # the AI: brief stays null, next_step carries the action.
    # AI_BRIEF (any RAISE_NEEDED) + fallback go to the AI draft.
    connections["Route by Verdict"] = {"main": [
        [{"index": 1, "node": "Merge Results", "type": "main"}],
        [{"index": 0, "node": "AI Update-List Brief Draft", "type": "main"}],
        [{"index": 0, "node": "AI Update-List Brief Draft", "type": "main"}],
    ]}
    connections["Groq Chat Model"] = {"ai_languageModel": [
        [{"index": 0, "node": "AI Update-List Brief Draft", "type": "ai_languageModel"}],
    ]}

    return {"id": WORKFLOW_ID, "active": True, "connections": connections,
            "name": WORKFLOW_NAME, "nodes": nodes, "pinData": {},
            "settings": {"executionOrder": "v1"}}


if __name__ == "__main__":
    wf = build()
    out = "/home/hatch/workspace/projects/ai-jan1-wage-update-checker/wageup.json"
    with open(out, "w") as f:
        json.dump(wf, f, indent=1, ensure_ascii=False)
    print("wrote", out, "nodes:", len(wf["nodes"]), "id:", wf["id"])
    print("webhookId:", WEBHOOK_ID)
