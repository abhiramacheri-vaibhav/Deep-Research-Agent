import json
import time
import uuid
from pathlib import Path

from my_agent.graph import graph
from my_agent.run import initial_state


ROOT = Path(__file__).resolve().parent
QUESTIONS_FILE = ROOT / "questions.json"
OUTPUT_DIR = ROOT / "results" / "agent"
RESULTS_FILE = ROOT / "agent_results.json"


def run_question(item: dict) -> dict:
    thread_id = f"eval-{item['id']}-{uuid.uuid4()}"

    config = {
        "configurable": {
            "thread_id": thread_id,
        },
        "max_concurrency": 4,
        "recursion_limit": 20,
    }

    print(f"\n[{item['id']}] {item['question']}")

    start = time.perf_counter()

    result = graph.invoke(
        initial_state(item["question"]),
        config=config,
    )

    latency = time.perf_counter() - start

    output_path = OUTPUT_DIR / f"{item['id']}.md"
    output_path.write_text(
        result["report"],
        encoding="utf-8",
    )

    record = {
        "id": item["id"],
        "domain": item["domain"],
        "question": item["question"],
        "latency_seconds": round(latency, 2),
        "research_rounds": result["round"],
        "sources": len(result["sources"]),
        "citation_coverage": result["citation_coverage"],
        "support_rate": result["support_rate"],
        "support_checks": [
            check.model_dump()
            for check in result.get("support_checks", [])
        ],
        "rewrite_count": result["rewrite_count"],
        "verdict": result["verdict"],
        "output_file": str(output_path.relative_to(ROOT.parent)),
    }

    print(
        f"Done in {latency:.1f}s | "
        f"sources={record['sources']} | "
        f"coverage={record['citation_coverage']:.0%} | "
        f"support={record['support_rate']:.0%} | "
        f"rewrites={record['rewrite_count']}"
    )

    return record


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    questions = json.loads(
        QUESTIONS_FILE.read_text(encoding="utf-8")
    )

    existing = []

    if RESULTS_FILE.exists():
        existing = json.loads(
            RESULTS_FILE.read_text(encoding="utf-8")
        )

    completed_ids = {
        record["id"]
        for record in existing
    }

    results = list(existing)

    for item in questions:
        if item["id"] in completed_ids:
            print(f"[{item['id']}] Already completed, skipping.")
            continue

        try:
            record = run_question(item)
            results.append(record)

            # Save after every question so an interrupted evaluation
            # can resume without repeating completed API calls.
            RESULTS_FILE.write_text(
                json.dumps(results, indent=2),
                encoding="utf-8",
            )

        except Exception as exc:
            print(
                f"[{item['id']}] ERROR: "
                f"{type(exc).__name__}: {exc}"
            )

    print(
        f"\nCompleted {len(results)}/{len(questions)} "
        "agent evaluations."
    )


if __name__ == "__main__":
    main()