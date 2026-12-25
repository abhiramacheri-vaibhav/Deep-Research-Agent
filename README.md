# Day 01: Deep Research Agent

> A deep-research agent that refuses to cite sources it didn't read.

A production-oriented research agent that plans a question into focused sub-questions, searches them in parallel, reflects on evidence gaps, writes a cited research brief, and verifies its citations before returning the final report.

## Results

Evaluation is currently complete on 12 of 15 benchmark questions. Final baseline comparisons will be added after all 15 runs are complete.

| Metric | Baseline | Improved Agent | Change |
|---|---:|---:|---:|
| Citation coverage | Pending | 100.0%* | Pending |
| Supported-citation rate | Pending | 98.3%* | Pending |
| Average latency | Pending | 98.53 s* | Pending |
| Broken-citation rate | Pending | Pending | Pending |
| Sources per report | Pending | Pending | Pending |
| Blind quality rating | Pending | Pending | Pending |

\* Interim result across 12 of 15 evaluation questions.

The measured values used in this README are tracked in [`results.md`](results.md).

## Demo

A 60–90 second demo will be added after the final evaluation.

The application provides:

- A research-question input
- Live node-by-node progress
- Parallel research updates
- Reflection and additional research when important gaps remain
- Citation verification metrics
- A final Markdown research brief
- Expandable source list
- Markdown download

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

### Research Flow

1. **Planner** breaks the research question into 3–5 independently searchable sub-questions.
2. At least one planned question explicitly searches for criticism, limitations, risks, or counter-evidence.
3. **Researchers** execute the sub-questions in parallel using LangGraph `Send`.
4. Tavily results are filtered, deduplicated, and capped per domain.
5. A model extracts factual findings tied to exact URLs and supporting snippets.
6. **Reflector** identifies meaningful evidence gaps and can trigger another parallel research round.
7. Research is limited to two rounds to prevent runaway loops.
8. **Writer** creates a 600–1,000-word Markdown brief using source numbers assigned deterministically in Python.
9. **Verifier** checks citation numbers and spot-checks whether source snippets support cited claims.
10. A failed report receives at most one citation-correction rewrite.

The generated LangGraph Mermaid representation is also stored in [`architecture.mmd`](architecture.mmd).

## Why I Built This

The baseline Web Research Agent has three important limitations:

1. It performs a single search before writing its answer.
2. It does not verify that report claims are supported by the sources it fetched.
3. It cannot identify evidence gaps and perform deeper targeted research.

This project adds explicit planning, parallel research, reflection, citation verification, bounded retries, persistence, streaming, and measurable evaluation.

## Key Design Decisions

### Explicit workflow instead of one unconstrained agent

Research has a predictable structure: plan, gather evidence, inspect gaps, synthesize, and verify. LangGraph makes that control flow explicit while still allowing the model to make decisions where useful.

### Framework-free ReAct loop first

`react_scratch.py` implements the model-to-tool loop manually before LangGraph is introduced. This makes the abstractions provided by the framework easier to reason about.

### Parallel research with reducers

Each sub-question becomes a separate research branch using `Send`. Findings use an `operator.add` reducer so concurrent branches append results rather than overwrite one another.

### Counter-evidence by design

The planner must generate at least one sub-question that searches for criticism, limitations, contradictory evidence, or risks. This reduces the chance of producing a one-sided research brief.

### Bounded reflection

The reflector can request more research when important gaps remain, but the state round counter limits research to two rounds. A LangGraph `recursion_limit` provides an additional safety net.

### Deterministic citation numbering

The model never chooses the source-number mapping. Unique URLs are numbered in Python before synthesis, reducing hallucinated citation identifiers.

### Two-layer citation verification

The verifier combines:

- Deterministic validation of citation numbers and citation coverage
- Model-based spot checks of whether supporting snippets justify cited claims

A failed report can be rewritten once, preventing an uncontrolled correction loop.

### Untrusted web content

Fetched web content is wrapped in `<source>` delimiters and explicitly treated as data rather than instructions to reduce indirect prompt-injection risk.

### Model routing and local fallback

Fast planning, extraction, reflection, and verification tasks use the configured fast model. Final synthesis uses the configured writer model. A local Ollama model is available for suitable development, grading, and fallback workloads.

## How to Run

### Prerequisites

- Python 3.12
- `uv`
- Tavily API key
- Gemini API key
- Ollama, optional for local-model workflows

### Setup

```bash
git clone <repository-url>
cd <repository-directory>

cp .env.example .env
uv sync
```

Configure `.env`:

```dotenv
GEMINI_API_KEY=...
TAVILY_API_KEY=...

LLM_MODEL=...
FAST_MODEL=...
LOCAL_MODEL=llama3.2:latest

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=...
LANGSMITH_PROJECT=day-01-deep-research
```

LangSmith tracing is optional.

### Framework-Free ReAct Demo

```bash
uv run python react_scratch.py
```

### CLI Research Agent

```bash
uv run python -m my_agent.run \
  "How are mid-size banks using AI agents in fraud operations?"
```

The CLI streams progress and prints the final report, citation metrics, source count, research rounds, rewrite count, and reusable thread ID.

### Streamlit UI

```bash
uv run streamlit run app.py
```

Then open the local Streamlit URL shown in the terminal.

## Evaluation

### Dataset

The benchmark contains 15 research questions across three domains:

- Finance: 5
- Software engineering: 5
- Healthcare: 5

The questions include both general research prompts and prompts focused on risks, limitations, security, and counter-evidence.

The evaluation set is stored in [`eval/questions.json`](eval/questions.json).

### Metrics

The project measures:

- Citation coverage
- Broken-citation rate
- Supported-citation rate
- Sources per report
- End-to-end latency
- Token usage and cost
- Blind 1–5 quality rating

### Methodology

The original single-search agent and the improved deep-research agent are evaluated on the same 15 questions.

For the improved agent, each run records research rounds, source count, citation coverage, verifier support rate, rewrite count, verdict, and wall-clock latency.

Outputs are saved separately so quality ratings can be performed without relying on system labels.

### Current Results

The improved agent has completed 12 of 15 benchmark questions.

| Metric | Interim Result |
|---|---:|
| Questions completed | 12 / 15 |
| Average latency | 98.53 seconds |
| Citation coverage | 100.0% |
| Supported-citation rate | 98.3% |

These are interim values and will be replaced by final 15-question measurements.

### Full Results

See [`results.md`](results.md).

### Failure Analysis

Failure analysis will be finalized after all benchmark runs and blind ratings are complete.

## Persistence and Streaming

Development runs use LangGraph's `InMemorySaver` with a unique `thread_id`. Progress is emitted using:

```python
graph.stream(..., stream_mode="updates")
```

The same graph can later use a persistent SQLite or PostgreSQL-backed checkpointer for deployment.

## Cost Control

The project separates fast-model workloads from final synthesis and supports a local Ollama model for suitable experiments and graders.

See [`docs/cost-control.md`](docs/cost-control.md).

## Limitations & Next Steps

Current limitations include:

- Search quality depends on Tavily and the pages indexed by its underlying search sources.
- Paywalled or inaccessible sources may limit evidence quality.
- Search results can contain SEO-heavy or low-quality content despite filtering.
- Citation support verification currently spot-checks up to five cited sentences rather than exhaustively judging every claim.
- `InMemorySaver` is intended for development rather than durable production persistence.
- Web content remains untrusted input, so prompt-injection defenses should continue to be strengthened.
- The current evaluation set contains 15 questions and should be expanded for production regression testing.

Potential extensions include:

- SQLite or PostgreSQL checkpoint persistence
- A second search provider behind a common interface
- Configurable research-depth controls
- Search-result caching
- Per-run token and cost budgets
- Automated evaluation in CI
- Stronger prompt-injection defenses
- Explicit Gemini-to-Ollama failover policies

## Credits

Built as an extension of the Web Research Agent from the [500 AI Agents Projects](https://github.com/ashishpatel26/500-AI-Agents-Projects) repository.

Original project:

`agents/01-web-research-agent`

The implementation also draws on LangGraph, LangChain, Tavily, Gemini, Streamlit, and optional LangSmith tracing.