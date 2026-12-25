# Cost Control

## Model Routing

The agent separates model workloads by task:

- `FAST_MODEL`: planning, extraction, reflection, and citation verification
- `LLM_MODEL`: final research synthesis and citation-correction rewrites
- `LOCAL_MODEL`: local Ollama model for suitable experiments, graders, and fallback workflows

This keeps expensive model usage focused on the synthesis step where output quality matters most.

## Local Model

The current local model is configured through:

```dotenv
LOCAL_MODEL=llama3.2:latest