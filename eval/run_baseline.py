import json
import os
import subprocess
import time
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


ROOT = Path(__file__).resolve().parent
QUESTIONS_FILE = ROOT / "questions.json"
OUTPUT_DIR = ROOT / "results" / "baseline"
RESULTS_FILE = ROOT / "baseline_results.json"


BASELINE_DIR_ENV = os.getenv("BASELINE_AGENT_DIR")

if BASELINE_DIR_ENV:
    BASELINE_DIR = Path(
        BASELINE_DIR_ENV
    ).expanduser().resolve()
else:
    BASELINE_DIR = None


def baseline_paths() -> tuple[Path, Path]:
    """
    Return the Python executable and agent.py path for the
    separately cloned baseline project.
    """
    if BASELINE_DIR is None:
        raise RuntimeError(
            "BASELINE_AGENT_DIR is not configured. "
            "Set it to the local path of "
            "500-AI-Agents-Projects/agents/"
            "01-web-research-agent."
        )

    if not BASELINE_DIR.exists():
        raise RuntimeError(
            "Baseline directory does not exist: "
            f"{BASELINE_DIR}"
        )

    python_path = (
        BASELINE_DIR
        / ".venv"
        / "bin"
        / "python"
    )

    agent_path = BASELINE_DIR / "agent.py"

    if not python_path.exists():
        raise RuntimeError(
            "Baseline virtual environment was not found at "
            f"{python_path}. Follow the baseline setup "
            "instructions before running this evaluation."
        )

    if not agent_path.exists():
        raise RuntimeError(
            "Baseline agent.py was not found at "
            f"{agent_path}."
        )

    return python_path, agent_path


def run_question(item: dict) -> dict:
    baseline_python, baseline_agent = baseline_paths()

    print(f"\n[{item['id']}] {item['question']}")

    start = time.perf_counter()

    process = subprocess.run(
        [
            str(baseline_python),
            str(baseline_agent),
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

    output_path = (
        OUTPUT_DIR
        / f"{item['id']}.txt"
    )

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
        "output_file": str(output_path.relative_to(ROOT.parent)),
    }


def main() -> None:
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Validate the baseline configuration before beginning
    # the evaluation loop.
    baseline_paths()

    questions = json.loads(
        QUESTIONS_FILE.read_text(
            encoding="utf-8"
        )
    )

    existing = []

    if RESULTS_FILE.exists():
        existing = json.loads(
            RESULTS_FILE.read_text(
                encoding="utf-8"
            )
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

            # Save after every successful question so the
            # evaluation can resume without repeating calls.
            RESULTS_FILE.write_text(
                json.dumps(
                    results,
                    indent=2,
                ),
                encoding="utf-8",
            )

        except Exception as exc:
            print(
                f"[{item['id']}] ERROR: "
                f"{type(exc).__name__}: {exc}"
            )

            # Stop after the first quota or execution error
            # rather than repeatedly consuming failed calls.
            break

    print(
        f"\nCompleted {len(results)}/"
        f"{len(questions)} "
        "baseline evaluations."
    )


if __name__ == "__main__":
    main()