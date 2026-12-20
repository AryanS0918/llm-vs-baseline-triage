# Data profile

Source file: `aa_dataset-tickets-multi-lang-5-2-50-version.csv`

- Total rows: 28,587
- Columns: subject, body, answer, type, queue, priority, language, version, tag_1, tag_2, tag_3, tag_4, tag_5, tag_6, tag_7, tag_8
- Languages: {'en': 16338, 'de': 12249}
- English rows: 16,338
- English rows by `version`: {400: 10441, 52: 5346, 51: 551}
- Missing subject (EN): 2,607
- Body length (chars, EN): median 377, min 6, max 1147
- Exact duplicate bodies (EN): 0
- Rows sharing first 25 words with another row (EN): 462

## `type` (EN)

| value | count | share |
|---|---:|---:|
| Incident | 6,571 | 40.2% |
| Request | 4,665 | 28.6% |
| Problem | 3,397 | 20.8% |
| Change | 1,705 | 10.4% |

## `queue` (EN)

| value | count | share |
|---|---:|---:|
| Technical Support | 4,737 | 29.0% |
| Product Support | 3,073 | 18.8% |
| Customer Service | 2,410 | 14.8% |
| IT Support | 1,942 | 11.9% |
| Billing and Payments | 1,595 | 9.8% |
| Returns and Exchanges | 820 | 5.0% |
| Service Outages and Maintenance | 664 | 4.1% |
| Sales and Pre-Sales | 513 | 3.1% |
| Human Resources | 348 | 2.1% |
| General Inquiry | 236 | 1.4% |

## `priority` (EN)

| value | count | share |
|---|---:|---:|
| medium | 6,618 | 40.5% |
| high | 6,346 | 38.8% |
| low | 3,374 | 20.7% |

## queue x priority (EN)

| queue                           |   high |   low |   medium |
|:--------------------------------|-------:|------:|---------:|
| Billing and Payments            |    483 |   342 |      770 |
| Customer Service                |    452 |   837 |     1121 |
| General Inquiry                 |     38 |   129 |       69 |
| Human Resources                 |     35 |   171 |      142 |
| IT Support                      |    938 |   178 |      826 |
| Product Support                 |    899 |   599 |     1575 |
| Returns and Exchanges           |    185 |   313 |      322 |
| Sales and Pre-Sales             |     88 |   188 |      237 |
| Service Outages and Maintenance |    467 |    83 |      114 |
| Technical Support               |   2761 |   534 |     1442 |

## PII scan (EN, subject + body)

| pattern | rows matching |
|---|---:|
| email | 0 |
| phone | 1 |
| url | 0 |
| placeholder_tag | 186 |

