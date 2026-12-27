import json
import time
import uuid
from pathlib import Path

from langchain_core.callbacks import (
    get_usage_metadata_callback,
)

from my_agent.graph import graph
from my_agent.run import initial_state


ROOT = Path(__file__).resolve().parent
QUESTIONS_FILE = ROOT / "questions.json"
OUTPUT_FILE = ROOT / "production_measurements.json"

# One question from each benchmark domain.
QUESTION_IDS = [
    "finance-01",
    "software-01",
    "healthcare-01",
]


def aggregate_usage(
    usage: dict,
) -> tuple[int, int, int]:
    input_tokens = 0
    output_tokens = 0
    total_tokens = 0

    for model_usage in usage.values():
        input_tokens += model_usage.get(
            "input_tokens",
            0,
        )
        output_tokens += model_usage.get(
            "output_tokens",
            0,
        )
        total_tokens += model_usage.get(
            "total_tokens",
            0,
        )

    return (
        input_tokens,
        output_tokens,
        total_tokens,
    )


def main() -> None:
    questions = json.loads(
        QUESTIONS_FILE.read_text(
            encoding="utf-8"
        )
    )

    selected = [
        item
        for item in questions
        if item["id"] in QUESTION_IDS
    ]

    results = []

    for item in selected:
        print(
            f"\n[{item['id']}] "
            f"{item['question']}"
        )

        config = {
            "configurable": {
                "thread_id": (
                    f"production-measurement-"
                    f"{item['id']}-"
                    f"{uuid.uuid4()}"
                ),
            },
            "max_concurrency": 4,
            "recursion_limit": 20,
        }

        start = time.perf_counter()

        with get_usage_metadata_callback() as cb:
            result = graph.invoke(
                initial_state(item["question"]),
                config=config,
            )

        latency = time.perf_counter() - start

        usage = cb.usage_metadata

        (
            input_tokens,
            output_tokens,
            total_tokens,
        ) = aggregate_usage(usage)

        record = {
            "id": item["id"],
            "domain": item["domain"],
            "question": item["question"],
            "latency_seconds": round(
                latency,
                2,
            ),
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "usage_by_model": usage,
            "sources": len(result["sources"]),
            "research_rounds": result["round"],
            "rewrite_count": result[
                "rewrite_count"
            ],
        }

        results.append(record)

        # Save after every successful run.
        OUTPUT_FILE.write_text(
            json.dumps(
                results,
                indent=2,
            ),
            encoding="utf-8",
        )

        print(
            f"Done in {latency:.1f}s | "
            f"input={input_tokens:,} | "
            f"output={output_tokens:,} | "
            f"total={total_tokens:,}"
        )

    if not results:
        raise RuntimeError(
            "No production measurements completed."
        )

    n = len(results)

    print("\n--- SUMMARY ---")
    print("Questions:", n)
    print(
        "Average latency:",
        round(
            sum(
                r["latency_seconds"]
                for r in results
            )
            / n,
            2,
        ),
        "seconds",
    )
    print(
        "Average input tokens:",
        round(
            sum(
                r["input_tokens"]
                for r in results
            )
            / n,
        ),
    )
    print(
        "Average output tokens:",
        round(
            sum(
                r["output_tokens"]
                for r in results
            )
            / n,
        ),
    )
    print(
        "Average total tokens:",
        round(
            sum(
                r["total_tokens"]
                for r in results
            )
            / n,
        ),
    )


if __name__ == "__main__":
    main()