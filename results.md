# Evaluation Results

## Status

Evaluation complete: 15 research questions were run through both the baseline and improved deep-research agent.

## Benchmark

The evaluation set contains 15 questions across three domains:

- Finance: 5
- Software engineering: 5
- Healthcare: 5

Both systems were evaluated on the same questions.

## Final Results

| Metric | Baseline | Improved Agent | Change |
|---|---:|---:|---:|
| Blind human quality rating | 2.80 / 5 | 3.93 / 5 | +1.13 points |
| Average latency | 4.06 s | 92.10 s | +88.04 s |
| Average sources per report | 5.00 | 14.67 | +193.4% |
| Reports with inline numbered citations | 0 / 15 | 15 / 15 | +15 reports |
| Verifier-recorded citation coverage | Not measured | 100.0% | N/A |
| Sampled citation support rate | N/A | 98.7% | N/A |
| Average research rounds | N/A | 1.8 | N/A |
| Citation-correction rewrites | N/A | 2 total | N/A |
| Broken-citation rate | N/A — no inline citations | Not separately reported | N/A |

## Quality Evaluation

All 30 outputs were anonymized and shuffled before rating.

Each response was rated independently from 1 to 5 using the same rubric for relevance, evidence, completeness, balance, and clarity.

Results:

- Baseline: 2.80 / 5
- Improved agent: 3.93 / 5
- Absolute improvement: +1.13 points
- Relative improvement over baseline: approximately 40.4%

The evaluator did not inspect the system mapping until all ratings were complete.

## Citation Evaluation

The baseline produced no inline numbered citations in any of its 15 reports.

Because the baseline generated no inline citations, a broken-citation percentage is not reported. Reporting 0% would be misleading because there were no inline citations to validate.

The improved agent produced inline numbered citations in all 15 reports and recorded 100.0% citation coverage through its verifier.

Its citation-support spot checks achieved a 98.7% sampled citation support rate across the 15-question benchmark. The verifier samples up to five cited sentences per report rather than exhaustively judging every factual sentence.

## Research Depth

The improved agent consulted an average of 14.67 unique sources per report compared with 5.00 for the single-search baseline.

The improved agent averaged 1.8 research rounds per question and performed two citation-correction rewrites across the full benchmark.

## Latency Trade-off

The baseline averaged 4.06 seconds per report.

The improved agent averaged 92.10 seconds per report.

The increased latency reflects the additional planning, parallel searches, evidence extraction, reflection, synthesis, and citation-verification stages. The improved agent prioritizes research depth and verifiability over minimum response latency.

## Cost Measurement

Token and cost-per-report measurements are pending reliable usage telemetry.

LangSmith tracing is configured, but trace ingestion currently returns HTTP 403. No unverified cost estimate is reported.

## Methodology Notes

- Both systems received the same 15 research questions.
- The improved-agent benchmark used the same Gemini configuration across all 15 runs.
- Ollama fallback results were not mixed into the headline benchmark.
- Quality ratings were completed blind before the system mapping was inspected.
- Baseline broken-citation rate is reported as N/A because the baseline generated no inline numbered citations.
- `results.md` is the source of truth for measured project numbers used in public materials.