# LifeRoute
**Can a student afford to finish a degree — and still have time to study?**

LifeRoute models the month-by-month cashflow and weekly time commitments of a UAE student, identifies when the plan first fails, and provides deterministic what-if results for the UI and AI optimization team.

## Start the backend

The tested backend is on the **areeba-backend** branch, awaiting approved integration into main. Clone that branch explicitly:

Python 3.12 recommended. No database, accounts, API keys, or paid services required.

```bash
git clone --branch areeba-backend https://github.com/Areebaaazam/LifeRoute.git
cd LifeRoute
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [interactive API documentation](http://127.0.0.1:8000/docs) while server runs. From another terminal:

```bash
curl -H "Content-Type: application/json" --data-binary @examples/demo-plan.json http://127.0.0.1:8000/v1/simulate
```

On Windows use `curl.exe`. [Integration contract](docs/INTEGRATION.md) | [Architecture diagram](docs/ARCHITECTURE.md) | [Demo request](examples/demo-plan.json)

## Calculation rules

- 1–120 months, indexed from 1; international currency inputs converted to canonical USD.
- Income = monthly support + other income + cash grant + hourly wage × weekly work hours × 52/12.
- Expense = living + transport + other costs + scheduled non-tuition bills + gross scheduled tuition − tuition discount. Three monthly expense fields and the tuition schedule must be entered explicitly; missing costs are rejected.
- Discount = percentage of scheduled gross tuition; a scholarship-loss scenario removes the waiver **and recurring scholarship cash grant**, starting on the selected month.
- Closing balance = opening balance + income − expense. A month closing below zero is a shortfall. Zero is not negative. A later recovery does not erase an earlier shortfall.
- Funding gap = max(0, −minimum closing balance). A positive final balance does **not** prove every month can be paid.
- Weekly workload = study + work + other committed hours. A plan is time-viable only if work hours and combined hours stay within the user's selected planning limits (default 20 and 60; not legal rules).
- The engine converts each booked component into USD cents using decimal ROUND_HALF_UP, sums the rounded components, and then translates display values independently. Display rounding may differ by a few cents from arithmetic performed on displayed figures.
- Monthly netting ignores within-month due-day ordering, investment returns, tax, overtime, changing rates and credit costs unless already reflected in input amounts. All scenarios are hypothetical, not a guarantee of work, funding, or fee changes.

The bundled [FX snapshot](data/exchange_rates.json) uses the [ECB's 24 December 2026 reference rates](https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261224.pdf), checked 28 December 2026, and project-fixed AED 3.6725 per USD. Conversion is currency units per EUR divided by USD units per EUR. Rates are informational and fixed for reproducibility, not live or transaction rates. Eleven currencies supported.

## Team handoff

| Component | Owner | Status |
|---|---|---|
| Calculation engine, scenarios, API, FX and GitHub | Areeba | Backend implemented; tested catalog and budget completeness |
| Student frontend and charts | Fejro | Integrate using v1 endpoints |
| Cheapest realistic fix and AI explanation | Yash | Candidate evaluation contract ready; own implementation pending |
| Sourced university data and presentation | Aiman | Five sourced partial records; personal expenses entered by students |

Start your own feature branch, keep teammate files intact, and use pull requests for integration. All student inputs are transient; do not commit real student information or secrets. Use only synthetic examples in GitHub. Host is local by default; deployment with public access requires extra security controls. The backend does not provide financial, visa or scholarship eligibility advice. No Devpost submission or public deployment is included in this backend foundation.
