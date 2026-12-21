# LLM vs Baseline: Support Ticket Triage

Does an LLM earn its cost when routing support tickets? This project compares an
LLM classifier against a TF-IDF + logistic regression baseline on intent and
urgency, using a hand-labelled gold set, and reports accuracy, cost, latency,
time saved, and failures.

> Work in progress. Results are filled in only after they exist (see PROGRESS.md).

## Data

Customer support tickets by Tobi Bueck (Softoft), file
`aa_dataset-tickets-multi-lang-5-2-50-version.csv` (file commit `255c10d`), from
https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets, downloaded
2026-12-20. Licence: CC BY-NC 4.0 (non-commercial use, attribution required).

The tickets are synthetic (no real customers); names, phones and account numbers
appear only as placeholder tags. English subset only: 16,338 tickets. The raw file
is not committed; `data/splits/` holds the 1,000-ticket sample derived from it.
Results on synthetic data may not carry over to real ticket streams.

## Results

_TBD_

## Limitations

_TBD_

## How to run

_TBD_
