# Split report

- Seed: 42; near-duplicate cosine threshold: 0.9
- English tickets: 16,338
- After exact-duplicate removal: 16,338
- After same-first-25-words removal: 16,096
- Candidates skipped as near-duplicates (cosine >= 0.9): 2
- Train / test / gold: 700 / 200 / 100

## Intent counts (dataset labels; gold column hidden until labelling is done)

| intent | train | test |
|---|---:|---:|
| technical_issue | 284 | 86 |
| product_question | 122 | 40 |
| billing_payment | 75 | 19 |
| returns_refund | 34 | 11 |
| outage_report | 33 | 9 |
| sales_inquiry | 20 | 5 |
| hr_request | 7 | 1 |
| general_other | 125 | 29 |

## Urgency counts

| urgency | train | test |
|---|---:|---:|
| low | 152 | 31 |
| medium | 282 | 89 |
| high | 266 | 80 |
