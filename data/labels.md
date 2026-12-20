# Label definitions

Written 2026-12-20, before any hand-labelling or model output. Do not edit after
gold labelling starts; if a definition changes, log it in PROGRESS.md.

Label each ticket on what the customer is asking for, using subject + body.
If two intents fit, pick the one the customer needs resolved first.

## Intent (8 labels)

| Label | Definition (one line) | Dataset queue(s) mapped |
|---|---|---|
| technical_issue | Something technical is broken or misbehaving for this customer (errors, bugs, integration, access, config) and they want it fixed. | Technical Support, IT Support |
| product_question | Questions about how a product works, its features, compatibility or setup, with nothing broken. | Product Support |
| billing_payment | Charges, invoices, payment methods, subscriptions or pricing on an existing account. | Billing and Payments |
| returns_refund | Wants to return, exchange or get a refund for something already bought. | Returns and Exchanges |
| outage_report | A service is down or degraded for many users, or asks about planned maintenance. | Service Outages and Maintenance |
| sales_inquiry | A prospective buyer asking about products, plans, quotes or demos before purchasing. | Sales and Pre-Sales |
| hr_request | Employment matters: hiring, payroll, leave, benefits, workplace policy. | Human Resources |
| general_other | Account admin, feedback, complaints or anything that fits none of the above. | Customer Service, General Inquiry |

Boundary rules:
- technical_issue vs outage_report: one customer's problem -> technical_issue;
  service-wide or many users / scheduled maintenance -> outage_report.
- technical_issue vs product_question: something broken -> technical_issue;
  "how do I / does it support" -> product_question.
- billing_payment vs returns_refund: refund for a returned item -> returns_refund;
  wrong charge or billing error -> billing_payment.

## Urgency (3 labels)

| Label | Definition (one line) | Dataset priority |
|---|---|---|
| high | Work or revenue is blocked now, security or data risk, or many users affected. | high |
| medium | Real problem or deadline, but a workaround exists or impact is limited. | medium |
| low | Questions, requests or feedback with no time pressure. | low |

## Team routing (fixed lookup from intent)

| Intent | Team |
|---|---|
| technical_issue | Technical Support |
| product_question | Product Support |
| billing_payment | Billing |
| returns_refund | Returns |
| outage_report | Operations |
| sales_inquiry | Sales |
| hr_request | HR |
| general_other | Customer Service |
