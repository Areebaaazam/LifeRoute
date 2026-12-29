# Integration quick reference (v1)

## Endpoints

- `GET /health`: health, API version and FX reference date.
- `GET /v1/exchange-rates`: supported currencies, reference date, checked-on date, source and units per USD.
- `GET /v1/universities`: Five sourced, partial university presets. Missing values are not zero.
- `POST /v1/simulate`: pure simulation. Complete input example: [demo-plan.json](../examples/demo-plan.json). Interactive OpenAPI: `http://127.0.0.1:8000/docs`.

### Fejro — browser integration

```javascript
const response = await fetch("http://127.0.0.1:8000/v1/simulate", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(plan)
});
const result = await response.json();
if (!response.ok) throw new Error(JSON.stringify(result.detail));
const timeline = result.baseline.timeline.map(row => ({
  month: row.label,
  income: Number(row.display.income),
  expenses: Number(row.display.expenses),
  balance: Number(row.display.closing_balance),
  deficit: row.is_deficit,
  weeklyHours: row.weekly_hours
}));
```

Calculation amounts are decimal strings. Parse for chart plotting only; do not recompute or round them in JS. Present the currency code beside each figure. `first_deficit_month` is one-based or null; `first_deficit_label` is YYYY-MM or null. Use `financially_viable`, `time_viable` and `feasible` independently. `summary.usd.funding_gap` is the maximum cumulative shortfall, not the final-month shortage. `weekly_hours.over_limit` flags exceeded user-set planning limits.

Both input and display currency are selected separately. Changing display currency only never changes feasibility. To switch input currency, the UI must convert existing input values deliberately or ask the user to re-enter; never reinterpret existing numbers silently. Exchange rates are a planning snapshot, not live rates.

### Yash — optimizer and AI integration

Use the same endpoint to test up to 12 candidate scenarios per request. Example:

```json
{"name":"Lose scholarship + reduce spending","changes":[{"from_month":7,"lose_scholarship":true,"monthly_living_cost":"1200"}]}
```

For each candidate, add an entry to `scenarios` and send the entire original plan. Each scenario is independent, starts at the same initial savings, and inherits baseline monthly values and baseline changes. Changes apply in listed order; overlapping later values win. A change starts at `from_month` (inclusive); optional `through_month` is inclusive. Omit the latter for the remainder of the degree. Never silently change the maximum work or study limit to make a fix feasible. Only recommend candidates with `feasible=true`; if none, say no tested candidate works. Rank by an explicitly explained burden/cost objective and constraints (Yash owns these). The API does not recommend extra debt or assert a payment plan is approved.

Payment plan alternative: supply `payment_plan:[{"month":1,"amount":"3000"},...]` as the entire replacement tuition schedule; total nominal gross tuition must exactly equal the baseline, and all due dates must be within the degree. The financial implications of discounts at different times are simulated; real universities must confirm the plan. A scenario can combine payment timing and other changes.

Use only numeric values produced by the API in AI explanations. If AI unavailable, the numerical baseline and scenarios still work without any AI. Validate returned candidate inputs again; do not execute model-produced code.

### Aiman — catalog interface

Populate [data/universities.json](../data/universities.json) with entries following [university-record.schema.json](university-record.schema.json). An example **synthetic** record is in [examples/university-record.example.json](../examples/university-record.example.json); do not copy its amounts into the live catalog. Each actual tuition/fee and scholarship record needs an official source URL, as-of date, program scope, and stated period; living cost estimates must be marked as estimates, ideally with source and range. No guessed policy or student eligibility.

The Dec 29 catalog includes five universities, with status `verified_partial`. Each array contains options, not simultaneous charges: choose the applicable rate (e.g. AUS 12–16 credits or part-time, then add overload only if applicable). Housing room types are alternatives. Source dates and labels must remain visible. No automatic scholarship eligibility, award amount, or credit/semester schedule is inferred. The selected actual credits, due months, award and payment schedule must be confirmed by the student. For a scholarship with a first-year-only pool spread across the degree, use the actual award instalments to set period-specific discounts; do not apply the advertised percent to every year. If a scholarship covers non-tuition fees or housing, enter the actual uncovered amounts for those costs (update upon loss using a separately prepared plan; the standard loss scenario only removes tuition waiver/recurring grant). No automatic interpretation of scholarship policies.

**Required inputs:** the API now rejects missing, null, blank or invalid `monthly.monthly_living_cost` (food and housing not elsewhere scheduled), `monthly.monthly_transport_cost`, `monthly.monthly_other_cost` (personal/other expenses) and absent `tuition_schedule` with 422. Keep unknown values blank in UI and block simulation until each is confirmed; never populate zero automatically. Explicit zero is allowed if covered by family or another payment already entered. `tuition_schedule: []` is valid only for intentionally tuition-free plans. Show a cost completeness warning before submission; API enforces the required fields, not the correctness of student estimates.

Use additive `scheduled_other_costs: [{"month":1,"amount":"7000"}]` for lump-sum non-tuition bills (housing, mandatory fees, deposits). They are included in expenses but not discounted by tuition scholarship or moved by tuition installment scenarios. If no scheduled fees apply (or they are intentionally covered in monthly other expenses), omit the list or use []. Do not double-count. Read new `timeline[].display.scheduled_other_cost` and `summary.display.total_scheduled_other_cost`. Refund entries are not automatically inferred; enter confirmed refunds as income in the correct month. Cost periods known only as 'per_course' cannot be mapped until the number of applicable courses is selected.

Manual entry remains usable. If actual fees or due months are unknown, label the estimate and require explicit confirmation; do not present the result as a confirmed affordability estimate.

## Failure modes

422 means invalid/missing data; render the field path and ask the student to correct it. 413 means oversized request; limit input. Network/500 errors should show that the simulation could not be calculated, not cached or fabricated numbers. Do not send names, student IDs or documents. API currently binds localhost in setup instructions; a hosted deployment needs HTTPS, explicit origins, proxy request/rate limits and security review.
