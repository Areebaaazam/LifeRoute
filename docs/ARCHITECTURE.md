# LifeRoute — architecture & ownership

```mermaid
flowchart LR
  U["Student"] --> F["Fejro: frontend<br/>Form · timeline · scenarios"]
  F -->|GET /v1/universities| API["Areeba: FastAPI"]
  F -->|POST /v1/simulate| API
  API --> E["Pure Decimal engine<br/>USD cashflow · workload"]
  FX["Dated ECB FX snapshot<br/>AED peg from project spec"] --> E
  D["Aiman: verified sources<br/>University dataset"] --> API
  E -->|baseline + scenarios| API
  API -->|structured results| F
  F -->|plan + results| Y["Yash: candidate selection<br/>AI explanation"]
  Y -->|candidate scenarios for verification| API
  API -->|feasibility + gap| Y
  Y -->|verified fix or no fix| F
```

**Trust boundary:** Only the deterministic engine computes money and hours. The optimizer proposes changes, then evaluates each through the same simulator. Never let a text model invent or overwrite numerical results. Private student data only travels within the frontend/backend deployment; do not send raw inputs to a third-party model without explicit consent. There is no persistent student database in this backend.

**Flow:** choose a university preset or manually enter values; frontend sends the full plan; backend converts each booked line into USD cents using the bundled dated snapshot; computes each month and independently evaluates alternative scenarios; frontend converts no amounts itself (use the returned display section); Yash can send candidate alternatives for verification and rank the resulting feasible options; the explanation quotes returned amounts only.

**Ownership:** The API and data interface are delivered here. Five sourced partial university records are included from Aiman’s data sheet, independently verified. Frontend and optimizer remain separately owned by their respective teammates. No user accounts, payment processing or external AI calls are present. Financial projections are estimates, not advice or a guarantee.
