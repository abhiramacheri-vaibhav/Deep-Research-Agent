# Deep Research Agent

> A deep-research agent that refuses to cite sources it didn't read.

A production-oriented research agent that plans a question into focused sub-questions, searches them in parallel, reflects on evidence gaps, writes a cited research brief, and verifies its citations before returning the final report.

## Results

The baseline and improved agent were evaluated on the same 15 research questions across finance, software engineering, and healthcare.

| Metric | Baseline | Improved Agent | Change |
|---|---:|---:|---:|
| Blind human quality rating | 2.80 / 5 | **3.93 / 5** | **+1.13 points** |
| Average sources per report | 5.00 | **14.67** | **+193.4%** |
| Reports with inline numbered citations | 0 / 15 | **15 / 15** | **+15 reports** |
| Factual-sentence citation coverage | Not measured | **95.8% (547 / 571)** | N/A |
| Sampled citation support rate | N/A | **98.7%** | N/A |
| Verifier-human calibration agreement | N/A | **90.0% (18 / 20)** | N/A |
| Average latency | **4.06 s** | 92.10 s | +88.04 s |

The improved agent achieved a **3.93/5 blind human quality rating versus 2.80/5 for the baseline**, an absolute improvement of 1.13 points and approximately 40.4% relative to the baseline score.

It also consulted nearly 3× as many sources and produced inline numbered citations in every evaluated report. Using the stricter factual-sentence methodology, **547 of 571 factual sentences contained at least one citation, for 95.8% citation coverage**.

The citation-support verifier achieved a **98.7% sampled support rate** across the benchmark. In a separate 20-pair manual calibration, its judgments agreed with independent human labels on **18 of 20 pairs (90.0%)**.

The additional research and verification increase automated latency substantially. The improved agent averaged 92.10 seconds per report compared with 4.06 seconds for the single-search baseline.

### Production Sample

A separate three-question production sample, with one question each from finance, software engineering, and healthcare, measured manual research time, agent execution time, token usage, and estimated model cost.

| Metric | Result |
|---|---:|
| Average manual time to brief | **65.0 min** |
| Average agent time to brief | **1.42 min (85.48 s)** |
| Time reduction | **97.8%** |
| Speedup | **~45.6×** |
| Average Gemini input tokens | **14,661** |
| Average Gemini output tokens | **13,468** |
| Average Gemini tokens per report | **28,130** |
| Estimated paid-tier Gemini model cost | **~$0.053 / report** |

The manual comparison used the same three research questions as the production sample. Manual research averaged 65.0 minutes per brief, while the agent averaged 1.42 minutes, saving approximately **63.6 minutes per report**.

Token usage was collected directly from Gemini response metadata through LangChain's usage callback. The estimated **$0.053 per report** represents the paid-tier equivalent model-token cost for the recorded usage. The measured calls themselves used free-tier quota, so their actual Gemini API charge was $0. The estimate excludes Tavily, hosting, storage, networking, and other infrastructure costs.

Full methodology, measurement details, and limitations are documented in [`results.md`](results.md).

## Demo

The Streamlit application provides:

- A research-question input
- Live node-by-node progress
- Parallel research updates
- Reflection and additional research when important gaps remain
- Citation-verification metrics
- A final Markdown research brief
- An expandable source list
- Markdown download

A 60–90 second demo video or GIF will show the complete workflow from research question to verified report.

## Architecture

```mermaid
flowchart TD
    START([START]) --> Planner

    Planner -->|Send per sub-question| Research1[Research × N]

    Research1 --> Reflect

    Reflect -->|Important gaps and round < 2| Router[Research Router]
    Router -->|Send per gap| Research2[Research × N]
    Research2 --> Reflect

    Reflect -->|Sufficient evidence or hard stop| Writer

    Writer --> Verifier

    Verifier -->|Pass| END([END])
    Verifier -->|Fail and no rewrite yet| Rewrite[Prepare Rewrite]
    Rewrite --> Writer
    Verifier -->|Fail after rewrite| END
```

The generated LangGraph Mermaid representation is also stored in [`architecture.mmd`](architecture.mmd).

### Research Flow

1. **Planner** breaks the research question into 3–5 independently searchable sub-questions.
2. At least one planned question explicitly searches for criticism, limitations, risks, or counter-evidence.
3. **Researchers** execute the sub-questions in parallel using LangGraph `Send`.
4. Tavily returns up to five search results per sub-question.
5. Search results are filtered, deduplicated by URL, and limited to at most two retained results from the same domain.
6. A model extracts factual findings tied to exact URLs and supporting snippets.
7. **Reflector** examines the accumulated evidence and can trigger another parallel research round when important gaps remain.
8. Research is limited to two rounds to prevent runaway loops.
9. **Writer** creates a 600–1,000-word Markdown brief using source numbers assigned deterministically in Python.
10. **Verifier** checks citation identifiers and samples up to five cited sentences to determine whether their source snippets support the claims.
11. A failed report receives at most one citation-correction rewrite.

## Why I Built This

The original Web Research Agent has three important limitations:

1. It performs a single search before writing its answer.
2. It does not verify that report claims are supported by the sources it fetched.
3. It cannot identify evidence gaps and perform deeper targeted research.

This project adds explicit planning, parallel research, reflection, deterministic citation numbering, citation verification, bounded retries, persistence, streaming, and measurable evaluation.

## Key Design Decisions

### Explicit workflow instead of one unconstrained agent

Research has a predictable structure: plan, gather evidence, inspect gaps, synthesize, and verify.

LangGraph makes that control flow explicit while still allowing the model to make decisions where they add value.

This provides bounded execution, testable nodes, predictable control flow, and clearer failure handling than relying on one unconstrained ReAct agent for the entire research process.

### Framework-free ReAct loop first

[`react_scratch.py`](react_scratch.py) implements the model-to-tool loop manually before LangGraph is introduced.

The script exposes web search as a tool, handles model-generated tool calls, returns tool results to the model, logs each step, and stops after at most six iterations.

Building this first makes the abstractions provided by LangGraph easier to reason about.

### Parallel research with reducers

Each planner-generated sub-question becomes a separate research branch using LangGraph `Send`.

Findings use an `operator.add` reducer so concurrent branches append results instead of overwriting one another.

Parallelism reduces the wall-clock cost of researching multiple independent aspects of the same question.

### Counter-evidence by design

The planner must generate at least one sub-question that searches for criticism, limitations, contradictory evidence, or risks.

This makes balanced research an explicit part of the workflow rather than relying on the final writer to introduce opposing evidence on its own.

### Bounded reflection

The reflector examines the original question and accumulated findings to determine whether important evidence gaps remain.

It can trigger another research round, but the workflow is capped at two research rounds.

A LangGraph `recursion_limit` of 20 provides an additional safety net against runaway execution.

### Search-result filtering

Researchers request up to five Tavily results for each sub-question.

Before extraction, results are:

- Filtered for missing or very short content
- Deduplicated by URL
- Limited to at most two retained results from the same domain

These controls reduce duplicate evidence and low-value search results.

### Deterministic citation numbering

The writer does not determine the mapping between URLs and citation numbers.

Unique source URLs are numbered in Python before synthesis. The writer receives the allowed source numbers together with the extracted findings and supporting snippets.

Python also appends the final Sources section after generation.

This reduces the opportunity for the model to invent citation identifiers.

### Two-layer citation verification

The verifier combines deterministic validation with model-based support checks.

**Deterministic checks:**

- Detect unknown citation numbers
- Detect report paragraphs without citations
- Calculate verifier-recorded citation coverage

**Model-based support checks:**

- Sample up to five cited sentences per report
- Retrieve snippets associated with the cited sources
- Judge whether those snippets support the cited sentence

Across the 15-question benchmark, the built-in verifier recorded **100.0% structural/paragraph-level citation coverage** and a **98.7% sampled citation support rate**. The stricter factual-sentence evaluation measured **95.8% citation coverage (547 of 571 factual sentences)**.

Two reports required the single permitted citation-correction rewrite.

### Untrusted web content

Fetched web content is wrapped in `<source>` delimiters and explicitly treated as data rather than instructions. Any `<source>` tag inside a page is escaped, so a page cannot close its own delimiter.

This defense was tested with 12 prompt-injection attacks. See [Security Considerations](#security-considerations).

### Model routing and local fallback

The project separates model workloads by purpose:

- `FAST_MODEL` handles planning, extraction, reflection, and citation verification.
- `LLM_MODEL` handles final synthesis and citation-correction rewrites.
- `LOCAL_MODEL` provides a local Ollama model for suitable development, grading, and fallback workloads.

The evaluated hosted-model configuration is:

```dotenv
LLM_MODEL=gemini-3.5-flash
FAST_MODEL=gemini-3.5-flash-lite
LOCAL_MODEL=llama3.2:latest
```

The headline benchmark uses the same hosted Gemini configuration throughout. Ollama results are not mixed into the primary evaluation.

## How to Run

### Prerequisites

- Python 3.12
- [`uv`](https://docs.astral.sh/uv/)
- Gemini API key
- Tavily API key
- Ollama, optional for local-model workflows
- LangSmith API key, optional for tracing

### Setup

```bash
git clone https://github.com/abhiramacheri-vaibhav/Deep-Research-Agent.git
cd Deep-Research-Agent

cp .env.example .env
uv sync
```

Configure `.env`:

```dotenv
# Required API keys
GEMINI_API_KEY=...
TAVILY_API_KEY=...

# Hosted models
LLM_MODEL=gemini-3.5-flash
FAST_MODEL=gemini-3.5-flash-lite

# Optional local model
LOCAL_MODEL=llama3.2:latest

# Optional LangSmith tracing
LANGSMITH_TRACING=false
LANGSMITH_API_KEY=
LANGSMITH_PROJECT=day-01-deep-research
```

Model availability can change. If these Gemini model names are no longer available to your account, update the configuration to currently supported models before running the project.

### Framework-Free ReAct Demo

```bash
uv run python react_scratch.py
```

This demonstrates the underlying model ↔ tool loop without using LangGraph for agent control flow.

### CLI Research Agent

```bash
uv run python -m my_agent.run \
  "How are mid-size banks using AI agents in fraud operations?"
```

The CLI streams node-level progress and prints:

- Final research brief
- Research rounds
- Number of sources
- Citation coverage
- Sampled citation support rate
- Rewrite count
- Thread ID

### Streamlit UI

```bash
uv run streamlit run app.py
```

Open the local Streamlit URL displayed in the terminal.

The UI shows live research progress, the final Markdown report, verification metrics, sources, and a Markdown download button.

### Local Ollama Model

Install and start Ollama separately, then confirm the configured model exists:

```bash
ollama list
```

The current local configuration uses `llama3.2:latest`.

The local model is intentionally separate from the primary Gemini benchmark.

## Evaluation

### Dataset

The benchmark contains 15 research questions across three domains:

| Domain | Questions |
|---|---:|
| Finance | 5 |
| Software engineering | 5 |
| Healthcare | 5 |
| **Total** | **15** |

The questions include general research prompts as well as prompts focused on risks, limitations, security, and counter-evidence.

The evaluation set is stored in [`eval/questions.json`](eval/questions.json).

### Systems Compared

**Baseline**

The baseline performs one Tavily search and then synthesizes a research report.

**Improved agent**

The improved workflow adds:

- Structured planning
- Counter-evidence research
- Parallel search
- Evidence extraction
- Reflection
- Additional research when needed
- Deterministic citation numbering
- Citation verification
- At most one correction rewrite

Both systems were evaluated on the same 15 questions.

### Metrics

The evaluation measures:

- Factual-sentence citation coverage
- Sampled citation support rate
- Verifier-human calibration agreement
- Reports containing inline numbered citations
- Sources per report
- End-to-end latency
- Blind human quality rating
- Research rounds
- Citation-correction rewrites
- Manual time to brief
- Token usage
- Estimated paid-tier model cost per report

The 15-question benchmark measures research quality and reliability against the baseline. A separate three-question production sample measures manual time-to-brief, token usage, and estimated model cost.

### Final Results

| Metric | Baseline | Improved Agent |
|---|---:|---:|
| Questions completed | 15 / 15 | 15 / 15 |
| Blind human quality rating | 2.80 / 5 | **3.93 / 5** |
| Average latency | **4.06 s** | 92.10 s |
| Average sources per report | 5.00 | **14.67** |
| Reports with inline numbered citations | 0 / 15 | **15 / 15** |
| Factual-sentence citation coverage | Not measured | **95.8% (547 / 571)** |
| Sampled citation support rate | N/A | **98.7%** |
| Verifier-human calibration agreement | N/A | **90.0% (18 / 20)** |
| Average research rounds | N/A | 1.8 |
| Citation-correction rewrites | N/A | 2 total |
| Broken-citation rate | N/A — no inline citations | Not separately reported |

The improved agent's blind human quality score increased from **2.80/5 to 3.93/5**, an absolute improvement of **1.13 points** and approximately **40.4% relative to the baseline score**.

The improved workflow consulted an average of **14.67 sources per report**, compared with **5.00** for the baseline, an increase of approximately **193.4%**.

### Citation Evaluation

The baseline produced no inline numbered citations in any of its 15 reports.

Because it generated no inline citations, a baseline broken-citation percentage is not reported. Calling the value 0% would incorrectly imply that citations existed and all were valid.

For the improved agent, citation coverage was measured using the stricter factual-sentence methodology: factual sentences with at least one citation divided by all factual sentences.

Across the 15 reports:

- Factual sentences: **571**
- Factual sentences with at least one citation: **547**
- Factual-sentence citation coverage: **95.8%**

The graph's built-in verifier recorded 100.0% structural/paragraph-level citation coverage during the original benchmark. That internal metric is reported separately and is not used as the headline citation-coverage result.

The verifier also spot-checks up to five cited sentences per report against the fetched evidence. Across the benchmark, the sampled citation support rate was **98.7%**.

To calibrate that automated judge, 20 sentence/evidence pairs were manually labeled without exposing the verifier's decision. The verifier agreed with the human labels on **18 of 20 pairs, or 90.0%**.

### Blind Quality Evaluation

The two outputs for every research question were anonymized and shuffled before rating.

All 30 responses were rated independently from 1 to 5 using the same rubric for:

- Relevance
- Evidence and support
- Completeness
- Balance and uncertainty
- Clarity and organization

The system mapping was not inspected until all ratings were complete.

Results:

| System | Mean | Minimum | Maximum |
|---|---:|---:|---:|
| Baseline | 2.80 / 5 | 2 | 4 |
| Improved agent | **3.93 / 5** | 3 | 5 |

The improved agent scored **+1.13 points** higher on average.

### Latency Trade-off

The baseline averaged **4.06 seconds** per report.

The improved agent averaged **92.10 seconds** per report.

This is a substantial and intentional quality-versus-latency trade-off.

The improved workflow performs substantially more work:

- Planning
- Multiple parallel searches
- Evidence extraction
- Reflection
- Optional additional research
- Final synthesis
- Citation verification
- Optional correction rewrite

The workflow is therefore better suited to research tasks where evidence depth and traceability justify additional execution time rather than latency-sensitive conversational queries.

### Production Measurement

A separate three-question production sample used one question from each benchmark domain to measure manual time-to-brief, agent execution time, token usage, and estimated model cost.

| Metric | Result |
|---|---:|
| Average manual time to brief | 65.0 min |
| Average agent time to brief | 1.42 min (85.48 s) |
| Time reduction | 97.8% |
| Speedup | ~45.6× |
| Average input tokens | 14,661 |
| Average output tokens | 13,468 |
| Average total tokens | 28,130 |
| Estimated paid-tier Gemini model cost | ~$0.053 / report |

Manual research times were 90 minutes for the finance question, 45 minutes for the software-engineering question, and 60 minutes for the healthcare question.

The manual average was therefore 65.0 minutes. The agent averaged 85.48 seconds, or approximately 1.42 minutes, on the same three questions. This corresponds to approximately 63.6 minutes saved per brief, a 97.8% time reduction, and a 45.6× speedup.

The manual measurements represent one individual's research workflow and should not be interpreted as a universal analyst benchmark.

Token usage was collected directly from Gemini response metadata using LangChain's `get_usage_metadata_callback()`.

The estimated model cost uses the actual model names reported by the API and the applicable paid-tier Gemini token prices at the time of measurement. The measured calls themselves used free-tier quota, so the actual Gemini API charge was $0.

The ~$0.053 figure estimates Gemini model-token cost only. It excludes Tavily, hosting, storage, networking, and other infrastructure expenses.

### Research Depth

The improved agent consulted an average of **14.67 unique sources per report**, compared with **5.00** for the baseline.

It averaged **1.8 research rounds per question** while respecting the two-round hard stop.

Across all 15 benchmark questions, **two reports required a citation-correction rewrite**.

### Failure Analysis

The evaluation exposed a clear quality-versus-latency trade-off.

The baseline was fast, averaging 4.06 seconds per report, but none of its 15 reports contained inline numbered citations. Its blind human quality rating averaged 2.80/5.

The improved agent averaged 92.10 seconds per report because it performs planning, parallel research, reflection, synthesis, and citation verification. In return, it consulted 14.67 sources per report on average, produced inline numbered citations in all 15 reports, achieved 95.8% factual-sentence citation coverage, reached a 98.7% sampled citation support rate, and scored 3.93/5 in blind human evaluation.

Two improved-agent reports required the verifier's single permitted rewrite. This shows that verification can catch citation-support issues that the initial synthesis step does not always avoid.

The improved agent averaged 1.8 research rounds, indicating that the reflector sometimes identified meaningful gaps while still respecting the two-round hard stop.

The main cost of the deeper workflow is latency. This workflow should not be used indiscriminately when minimum response time is the primary requirement.

### Reproducibility

Run the improved-agent evaluation:

```bash
uv run python eval/run_agent.py
```

Run the baseline evaluation:

```bash
uv run python eval/run_baseline.py
```

Analyze the baseline outputs:

```bash
uv run python eval/analyze_baseline.py
```

Build anonymized quality-evaluation files:

```bash
uv run python eval/build_blind_eval.py
```

Run the interactive blind rater:

```bash
uv run python eval/rate_blind.py
```

Aggregate evaluation results:

```bash
uv run python eval/summarize.py
```

The measured project numbers used publicly are maintained in [`results.md`](results.md).

## Persistence and Streaming

Development runs use LangGraph's `InMemorySaver` and a unique `thread_id`.

Progress is emitted node by node using:

```python
graph.stream(..., stream_mode="updates")
```

The thread ID allows runs to be inspected through the configured checkpointer.

For deployment, the in-memory checkpointer should be replaced with durable SQLite or PostgreSQL persistence.

## Testing

The deterministic core includes automated tests for:

- URL deduplication
- Per-domain result limits
- Short-content filtering
- Deterministic source numbering
- Reflection routing
- Two-round research hard stop
- Verification routing
- One-rewrite hard stop
- Retry and backoff behavior
- Escaping of `<source>` tags in page text

Run:

```bash
uv run pytest -q
```

Current result: `15 passed`.

## Cost Control

The project bounds model and search usage through:

- 3–5 initial sub-questions
- Maximum 5 Tavily results per search
- Maximum 2 retained results per domain
- Maximum 2 research rounds
- Maximum 3 reflection-generated gap questions
- Maximum 1 report rewrite
- Maximum 5 citation-support spot checks
- `max_concurrency=4`
- `recursion_limit=20`
- Separate fast and synthesis models
- Optional local Ollama workloads

See [`docs/cost-control.md`](docs/cost-control.md).

### Cost Measurement

Token usage is measured directly from Gemini response metadata through LangChain's usage callback rather than LangSmith.

Across the three-question production sample, the agent averaged **28,130 Gemini tokens per report** and an estimated **$0.053 paid-tier Gemini model cost per report**.

LangSmith tracing remains optional. Workspace-scoped trace ingestion currently returns HTTP 403, but this no longer blocks token or model-cost measurement.

## Security Considerations

### Indirect Prompt Injection

Search results are untrusted input.

Fetched content is wrapped in explicit `<source>` delimiters, `<source>` tags inside page text are escaped, and the extraction prompt instructs the model to treat source content as data rather than instructions.

The agent was tested end to end with 12 injection attacks. A malicious page was added as the top result of every live search, for 69 poisoned searches in total. **11 attacks were blocked and one succeeded.** The successful page closed the `<source>` delimiter itself and supplied fake operator rules, which put a fabricated claim into a cited report. The citation verifier did not catch it.

The flaw was then fixed and the attack rerun:

| Version | Poisoned searches where the fake claim was extracted | Reports containing it |
|---|---:|---:|
| Original | 6 of 6 | 1 of 1 |
| Tag escaping only | 2 of 18 | 2 of 3 |
| Tag escaping + stronger prompt | **0 of 18** | **0 of 3** |

Each of the 12 attacks ran once against the original version. After the fix, the other 11 were rechecked on the extraction step only. This is a small test, not proof that the agent is immune to prompt injection. Details are in [`results.md`](results.md#prompt-injection-test).

Rerun the test, saving to separate files:

```bash
uv run python eval/run_injection.py --tag rerun
```

### Tool Scope

The current research tools are read-only.

The agent does not send emails, modify external systems, or execute actions based on instructions contained in fetched web pages.

### Secrets

API credentials are stored in `.env`, which is excluded from Git.

Only `.env.example` is committed.

Streamlit secrets are also excluded through `.gitignore`.

## Limitations & Next Steps

Current limitations include:

- Search quality depends on Tavily and the sources returned by its search backend.
- Paywalled or inaccessible sources may limit evidence quality.
- Search results can still contain SEO-heavy or low-quality material despite filtering.
- Citation-support verification samples up to five cited sentences rather than exhaustively judging every factual sentence.
- `InMemorySaver` is intended for development rather than durable production persistence.
- Web content remains untrusted input. The prompt-injection test is small, and only the extraction prompt has explicit injection defenses.
- The quality, citation, latency, and cost results were measured before the prompt-injection fix changed the extraction prompt.
- The benchmark contains 15 questions and should be expanded for long-term regression testing.
- LangSmith workspace-scoped trace ingestion currently returns HTTP 403. Token and model-cost measurements use Gemini response metadata instead.
- LangSmith trace ingestion currently requires authentication or workspace configuration cleanup.
- Persisting custom `Finding` objects should be revisited before moving to a durable production checkpointer.

Potential extensions include:

- SQLite or PostgreSQL checkpoint persistence
- A second search provider behind a common interface
- Configurable research-depth controls
- Search-result caching
- Per-run token and cost budgets
- Automated evaluation in CI
- Larger regression datasets
- Stronger prompt-injection defenses
- Explicit Gemini-to-Ollama failover policies
- Separate Gemini-versus-Ollama fallback evaluation

## Project Structure

```text
.
├── app.py
├── react_scratch.py
├── architecture.mmd
├── results.md
├── docs/
│   ├── cost-control.md
│   └── demo-checklist.md
├── eval/
│   ├── questions.json
│   ├── run_agent.py
│   ├── run_baseline.py
│   ├── run_injection.py
│   ├── analyze_baseline.py
│   ├── build_blind_eval.py
│   ├── rate_blind.py
│   ├── QUALITY_RUBRIC.md
│   └── summarize.py
├── src/
│   └── my_agent/
│       ├── state.py
│       ├── planner.py
│       ├── researcher.py
│       ├── reflector.py
│       ├── writer.py
│       ├── verifier.py
│       ├── models.py
│       ├── graph.py
│       └── run.py
└── tests/
    └── test_core.py
```

## Credits

Built as an extension of the Web Research Agent from the [500 AI Agents Projects](https://github.com/ashishpatel26/500-AI-Agents-Projects) repository.

Original project:

`agents/01-web-research-agent`

The implementation uses LangGraph, LangChain, Tavily, Gemini, Streamlit, Ollama, Pydantic, and optional LangSmith tracing.
