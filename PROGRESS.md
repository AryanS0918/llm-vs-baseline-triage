# Progress log

Working notes for `llm-vs-baseline-triage`. Each finished task adds a dated entry
with the numbers and a **README-ready** snippet you can paste straight in.
Weak results get logged here too, not hidden.

## Status

| Phase | Task | Status |
|---|---|---|
| Day 1 | 1.1 Repo setup (.gitignore, .env.example, structure) | Done |
| Day 1 | 1.2 Dataset check: fields, licence, distributions, PII | Done |
| Day 1 | 1.3 Decide labels + write `data/labels.md` | Done |
| Day 1 | 1.4 Sample 1,000 EN tickets, dedupe, split 700/200/100 | Done |
| Day 1 | 1.5 Hand-label 100 gold tickets (Aryan only, no model output) | Next (Aryan) |
| Day 1 | 1.6 Baseline: TF-IDF + LR, scored on 200 test set | |
| Day 2 | 2.1 LLM script: JSON schema, retries, cost/latency log | |
| Day 2 | 2.2 Prompt iteration on test set only | |
| Day 2 | 2.3 Freeze prompt, one run on gold; metrics + bootstrap CIs | |
| Day 3 | 3.1 Manual triage timing (20 tickets) | |
| Day 3 | 3.2 Rate 30 draft replies (single rater) | |
| Day 3 | 3.3 Failure analysis: 10 worst errors | |
| Day 3 | 3.4 Streamlit app | |
| Day 3 | 3.5 README results table, limitations, AI_USAGE.md | |
| Mon | 4.1 Push, fresh-clone check, resume line | |

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-12-18 | Project name `llm-vs-baseline-triage` | Name states the comparison |
| 2026-12-18 | Dataset: Tobi Bueck / Softoft customer support tickets | Only candidate with real urgency (priority) and team (queue) labels |
| 2026-12-20 | Licence confirmed: CC BY-NC 4.0 (HF repo), non-commercial portfolio use OK, must credit | Source is the Hugging Face repo, not Kaggle |
| 2026-12-20 | 8 intents from queue (Tech+IT merged; Customer Service+General Inquiry merged; HR kept separate); urgency = priority; team = fixed lookup from intent | Baseline must train on dataset labels; HR kept distinct at Aryan's call |
| 2026-12-21 | Gold set fully random, not stratified | Matches real traffic; accepted that HR/Sales per-class results will be noisy |
| 2026-12-21 | LLM: Anthropic Claude Haiku; hard spend cap $5 | Cheap, fast, official SDK |
| 2026-12-20 | English rows only | Labelling and reply rating must be done by Aryan in a language he reads |
| 2026-12-20 | Local Python is 3.10.12 (brief says 3.11) | Use 3.11 in a venv, or note 3.10 in README |

## Log

### 2026-12-20 · 1.1 Repo setup
Created the brief's structure: `src/`, `tests/`, `results/`, `data/`, `.gitignore`
(ignores `.env`, `data/raw/`, `*.docx`, `*.pdf`), `.env.example`, stub README,
AI_USAGE.md, labels.md. No git repo initialised yet.

### 2026-12-20 · 1.2 Dataset check
Script: `src/inspect_data.py` -> `results/data_profile.md`.

- File: `aa_dataset-tickets-multi-lang-5-2-50-version.csv` from the Hugging Face repo
  `Tobi-Bueck/customer-support-tickets`, file commit `255c10d`.
- 28,587 rows: 16,338 English, 12,249 German. Body median 377 chars.
- Fields: subject, body, answer, type, queue, priority, language, version, tag_1..tag_8.
- `queue`: 10 values (Technical Support 29%, Product Support 19%, Customer Service 15%,
  IT Support 12%, Billing 10%, Returns 5%, Outages 4%, Sales 3%, HR 2%, General Inquiry 1%).
- `priority`: 3 values: medium 41%, high 39%, low 21%.
- `type`: Incident 40%, Request 29%, Problem 21%, Change 10%.
- Mixed generator versions in one file (`version` 400 / 52 / 51).
- Duplicates: 0 exact; 445 EN rows share their first 25 words with another row
  (templated text). Must dedupe across splits in 1.4.
- PII: 0 emails, 0 URLs, 1 dummy phone (+1234567890), 186 rows with placeholder
  tags like `<name>`, `<tel_num>`, `<acc_num>`. Already masked; fine to send to an API.
- Label noise spotted by eye: a digital-marketing question is labelled
  "Human Resources". Expect the dataset labels to disagree with hand labels sometimes.

**Licence:** CC BY-NC 4.0, confirmed on the Hugging Face repo page (2026-12-20).

**README-ready (Data section):**
> Data: Customer support tickets by Tobi Bueck (Softoft), multi-language release
> `aa_dataset-tickets-multi-lang-5-2-50-version.csv` (file commit `255c10d`), from
> https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets, downloaded
> 2026-12-20. Licence: CC BY-NC 4.0 (non-commercial use, attribution). Synthetic tickets
> (no real customers); names, phones and account numbers appear only as placeholder
> tags. English subset used: 16,338 tickets, 10 queues, 3 priority levels.
> Results on synthetic data may not carry over to real ticket streams.

### 2026-12-20 · 1.3 Labels
`data/labels.md` written before any labelling: 8 intents with one-line definitions
and boundary rules, 3 urgency levels, intent -> team lookup.
Watch-out: hr_request is ~2% of English tickets, so a random 100-ticket gold set
would hold only about 2. Decide sampling strategy in 1.4.

**README-ready (Method):**
> Labels: 8 intents derived from the dataset's 10 queues (Technical + IT Support
> merged; Customer Service + General Inquiry merged), 3 urgency levels from the
> dataset's priority field, and a fixed intent-to-team lookup. Definitions were
> written before any labelling (`data/labels.md`).

### 2026-12-21 · 1.4 Splits
Script: `src/make_splits.py` (seed 42) -> `data/splits/`, `data/gold_100_labelling.xlsx`,
`results/split_report.md`. Tests: `tests/test_splits.py`, `tests/test_import_gold.py` (7 pass).

- Cleaned `<br>` tags to newlines; text = subject + body.
- 16,338 EN tickets -> 0 exact duplicates -> 16,096 after dropping tickets that share
  their first 25 words -> shuffled, and kept only tickets with TF-IDF cosine < 0.9 to
  every ticket already kept (2 skipped). Train / test / gold = 700 / 200 / 100.
- Fully random, so rare intents are thin: hr_request has 7 train and 1 test ticket,
  sales_inquiry 20 and 5. **Expect the baseline to do badly on these and per-class
  numbers for them to be unreliable. Say so in the README.**
- Gold dataset labels are in `data/splits/gold_dataset_labels.csv`. Do not open it
  until hand-labelling is done.

**README-ready (Method):**
> Sampling: 1,000 English tickets drawn at random (seed 42) after removing exact
> duplicates, tickets sharing their first 25 words, and any pair with TF-IDF cosine
> similarity >= 0.9, so no near-duplicates cross splits. Split 700 train / 200 test /
> 100 hand-labelled gold. The gold set is not stratified, so rare intents (HR, Sales)
> have very few examples.

### Next
- 1.5 (Aryan): open `data/gold_100_labelling.xlsx`, label intent + urgency with the
  dropdowns using `data/labels.md`, then run `python src/import_gold.py data/gold_100_labelling.xlsx`.
- Meanwhile: 1.6 baseline on the test set, 2.1 LLM script.
