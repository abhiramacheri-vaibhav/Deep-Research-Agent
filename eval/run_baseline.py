import json
import subprocess
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent
QUESTIONS_FILE = ROOT / "questions.json"
OUTPUT_DIR = ROOT / "results" / "baseline"
RESULTS_FILE = ROOT / "baseline_results.json"

BASELINE_DIR = Path(
    "/Users/vaibhav/Vaibhav's Projects/"
    "Agentic AI Projects/500-AI-Agents-Projects/"
    "agents/01-web-research-agent"
)

BASELINE_PYTHON = BASELINE_DIR / ".venv" / "bin" / "python"
BASELINE_AGENT = BASELINE_DIR / "agent.py"


def run_question(item: dict) -> dict:
    print(f"\n[{item['id']}] {item['question']}")

    start = time.perf_counter()

    process = subprocess.run(
        [
            str(BASELINE_PYTHON),
            str(BASELINE_AGENT),
            "--query",
            item["question"],
        ],
        cwd=BASELINE_DIR,
        capture_output=True,
        text=True,
        timeout=300,
    )

    latency = time.perf_counter() - start

    if process.returncode != 0:
        raise RuntimeError(
            process.stderr.strip()
            or "Baseline process failed."
        )

    output = process.stdout

    output_path = OUTPUT_DIR / f"{item['id']}.txt"
    output_path.write_text(
        output,
        encoding="utf-8",
    )

    print(f"Done in {latency:.1f}s")

    return {
        "id": item["id"],
        "domain": item["domain"],
        "question": item["question"],
        "latency_seconds": round(latency, 2),
        "output_file": str(output_path),
    }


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
            print(
                f"[{item['id']}] "
                "Already completed, skipping."
            )
            continue

        try:
            record = run_question(item)
            results.append(record)

            RESULTS_FILE.write_text(
                json.dumps(results, indent=2),
                encoding="utf-8",
            )

        except Exception as exc:
            print(
                f"[{item['id']}] ERROR: "
                f"{type(exc).__name__}: {exc}"
            )

            # Stop after the first quota/error condition rather
            # than repeatedly consuming failed requests.
            break

    print(
        f"\nCompleted {len(results)}/{len(questions)} "
        "baseline evaluations."
    )


if __name__ == "__main__":
    main()