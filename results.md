# Evaluation Results

## Status

Evaluation complete.

The project uses two complementary evaluation sets:

1. A 15-question benchmark across finance, software engineering, and healthcare for baseline comparison, citation quality, research depth, latency, and blind human quality.
2. A three-question production sample, one question from each domain, for manual time-to-brief comparison, token usage, and estimated paid-tier model cost.

## 15-Question Benchmark

Both the baseline and improved agent were evaluated on the same 15 research questions:

- Finance: 5
- Software engineering: 5
- Healthcare: 5

### Final Results

| Metric | Baseline | Improved Agent | Change |
|---|---:|---:|---:|
| Blind human quality rating | 2.80 / 5 | 3.93 / 5 | +1.13 points |
| Average latency | 4.06 s | 92.10 s | +88.04 s |
| Average sources per report | 5.00 | 14.67 | +193.4% |
| Reports with inline numbered citations | 0 / 15 | 15 / 15 | +15 reports |
| Factual-sentence citation coverage | Not measured | 95.8% (547 / 571) | N/A |
| Sampled citation support rate | N/A | 98.7% | N/A |
| Verifier-human calibration agreement | N/A | 90.0% (18 / 20) | N/A |
| Average research rounds | N/A | 1.8 | N/A |
| Citation-correction rewrites | N/A | 2 total | N/A |
| Broken-citation rate | N/A — no inline citations | Not separately reported | N/A |

## Citation Coverage

Citation coverage follows the benchmark definition:

> factual sentences with at least one citation divided by all factual sentences.

The 15 improved-agent reports contained 571 sentences classified as factual. Of those, 547 contained at least one inline numbered citation.

**Citation coverage: 547 / 571 = 95.8%.**

Factual-sentence classification was performed with the configured local Ollama model so this evaluation did not consume additional hosted-model quota.

The graph's built-in verifier also recorded 100.0% structural/paragraph-level citation coverage during the original benchmark. That value is retained as an internal verifier metric but is not used as the headline citation-coverage result because the factual-sentence methodology is stricter.

The baseline produced no inline numbered citations in any of its 15 reports. Rather than treating its earlier paragraph-level calculation as equivalent to the factual-sentence metric, the final results report the directly observed result: 0 of 15 baseline reports contained inline numbered citations.

## Citation Support

The improved agent's verifier samples up to five cited sentences per report and judges whether the fetched evidence supports each sentence.

Across the 15-question benchmark, the sampled citation support rate was **98.7%**.

### Verifier Calibration

To calibrate the automated support judge, 20 sentence/evidence pairs were collected and labeled manually without exposing the verifier's decision during labeling.

Results:

- Human-labeled pairs: 20
- Verifier-human agreements: 18
- Verifier-human agreement: **90.0%**

The 98.7% support rate should therefore be interpreted as a sampled automated metric whose judge achieved 90.0% agreement with the manual calibration sample.

## Blind Quality Evaluation

All 30 baseline/improved outputs were anonymized and shuffled before rating.

Each response was rated independently from 1 to 5 using the same rubric for relevance, evidence, completeness, balance, and clarity.

Results:

- Baseline: 2.80 / 5
- Improved agent: 3.93 / 5
- Absolute improvement: +1.13 points
- Relative improvement over baseline: approximately 40.4%
- Baseline range: 2–4
- Improved-agent range: 3–5

The evaluator did not inspect the system mapping until all ratings were complete.

## Research Depth

The improved agent consulted an average of **14.67 unique sources per report**, compared with **5.00** for the single-search baseline.

That is an increase of approximately **193.4%**.

The improved agent averaged **1.8 research rounds per question** and performed **two citation-correction rewrites** across the full 15-question benchmark.

## Benchmark Latency

The baseline averaged **4.06 seconds** per report.

The improved agent averaged **92.10 seconds** per report.

This comparison measures automated baseline versus automated deep-research execution. It is separate from the manual time-to-brief measurement below.

The increased latency reflects the additional planning, parallel searches, evidence extraction, reflection, synthesis, and citation verification performed by the improved workflow.

## Three-Question Production Measurement

A separate production sample used one question from each benchmark domain:

- `finance-01`
- `software-01`
- `healthcare-01`

These three runs were used to measure wall-clock time, token usage, and estimated paid-tier Gemini model cost.

### Time to Brief

Manual research times on the same three questions were:

| Domain | Manual time |
|---|---:|
| Finance | 90 min |
| Software engineering | 45 min |
| Healthcare | 60 min |
| **Average** | **65.0 min** |

The agent averaged **85.48 seconds**, or approximately **1.42 minutes**, on the same three-question production sample.

Compared with the 65-minute manual average:

- Time saved per brief: approximately **63.6 minutes**
- Time reduction: approximately **97.8%**
- Speedup: approximately **45.6×**

The manual times are self-measured and should be interpreted as an individual workflow comparison rather than a universal analyst benchmark.

### Token Usage

Average usage across the three production runs:

- Input tokens: **14,661**
- Output tokens: **13,468**
- Total tokens: **28,130**

Usage was collected directly from LangChain/Gemini response metadata with `get_usage_metadata_callback()`.

### Estimated Model Cost

The three-run sample used the actual model names reported by the Gemini API:

- `gemini-3.5-flash-lite`
- `gemini-3.6-flash`

Using the applicable paid-tier Gemini API input/output token prices at the time of measurement, the estimated model costs were approximately:

| Run | Estimated model cost |
|---|---:|
| Finance | $0.0480 |
| Software engineering | $0.0617 |
| Healthcare | $0.0480 |
| **Average** | **$0.0526** |

Rounded public metric:

**~$0.053 estimated paid-tier Gemini model cost per research report.**

These runs used free-tier quota, so the actual charge for the measured calls was $0. The $0.053 figure estimates what the same recorded token usage would cost at the applicable paid-tier API rates.

This estimate covers Gemini model tokens only. It does not include Tavily, hosting, storage, networking, or other infrastructure costs.

## Rate-Limit Controls

The production workflow uses:

- `max_concurrency=4`
- Bounded exponential backoff
- Retry handling for rate limits, resource exhaustion, timeouts, and temporary service failures
- Jitter to reduce synchronized retries across parallel branches
- A maximum of four attempts per wrapped external operation

Long-duration quota exhaustion still fails after the bounded retry policy rather than looping indefinitely.

## Methodology Notes

- Both systems received the same 15 benchmark questions.
- The improved-agent benchmark used the same hosted Gemini configuration throughout.
- Ollama fallback results were not mixed into the headline hosted-model benchmark.
- Factual-sentence citation coverage was evaluated separately using the local model.
- Quality ratings were completed blind before the system mapping was inspected.
- Citation-support calibration labels were completed without exposing verifier decisions.
- Baseline broken-citation rate is reported as N/A because the baseline generated no inline numbered citations.
- The three-question production sample is reported separately from the 15-question benchmark.
- Manual time-to-brief values are self-measured.
- Estimated cost represents Gemini model-token cost, not total system cost.
- `results.md` is the source of truth for measured project numbers used in public materials.

## LangSmith Status

LangSmith tracing remains configured but workspace-scoped trace ingestion returns HTTP 403.

This does not affect the final token/cost measurement because token usage is collected directly from Gemini response metadata through LangChain's usage callback.