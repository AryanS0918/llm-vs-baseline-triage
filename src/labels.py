"""Single source of truth for the label set. Mirrors data/labels.md."""

INTENTS = [
    "technical_issue",
    "product_question",
    "billing_payment",
    "returns_refund",
    "outage_report",
    "sales_inquiry",
    "hr_request",
    "general_other",
]

URGENCIES = ["low", "medium", "high"]

QUEUE_TO_INTENT = {
    "Technical Support": "technical_issue",
    "IT Support": "technical_issue",
    "Product Support": "product_question",
    "Billing and Payments": "billing_payment",
    "Returns and Exchanges": "returns_refund",
    "Service Outages and Maintenance": "outage_report",
    "Sales and Pre-Sales": "sales_inquiry",
    "Human Resources": "hr_request",
    "Customer Service": "general_other",
    "General Inquiry": "general_other",
}

PRIORITY_TO_URGENCY = {"low": "low", "medium": "medium", "high": "high"}

INTENT_TO_TEAM = {
    "technical_issue": "Technical Support",
    "product_question": "Product Support",
    "billing_payment": "Billing",
    "returns_refund": "Returns",
    "outage_report": "Operations",
    "sales_inquiry": "Sales",
    "hr_request": "HR",
    "general_other": "Customer Service",
}
