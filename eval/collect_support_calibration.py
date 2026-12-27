import json
import uuid
from pathlib import Path

from my_agent.graph import graph
from my_agent.run import initial_state


ROOT = Path(__file__).resolve().parent
QUESTIONS_FILE = ROOT / "questions.json"
OUTPUT_FILE = ROOT / "support_calibration_pairs.json"

TARGET_PAIRS = 20


def main() -> None:
    if OUTPUT_FILE.exists():
        existing = json.loads(
            OUTPUT_FILE.read_text(encoding="utf-8")
        )

        existing_pairs = existing.get("pairs", [])

    if len(existing_pairs) >= TARGET_PAIRS:
        raise RuntimeError(
            f"{OUTPUT_FILE} already contains "
            f"{len(existing_pairs)} calibration pairs. "
            "Refusing to overwrite the completed calibration data. "
            "Delete the file explicitly only if you intend to "
            "regenerate and relabel the calibration dataset."
        )

    questions = json.loads(
        QUESTIONS_FILE.read_text(encoding="utf-8")
    )

    pairs = []

    for item in questions:
        if len(pairs) >= TARGET_PAIRS:
            break

        print(
            f"\n[{item['id']}] "
            f"{item['question']}"
        )

        config = {
            "configurable": {
                "thread_id": (
                    f"calibration-{item['id']}-"
                    f"{uuid.uuid4()}"
                ),
            },
            "max_concurrency": 4,
            "recursion_limit": 20,
        }

        result = graph.invoke(
            initial_state(item["question"]),
            config=config,
        )

        checks = result.get(
            "support_checks",
            [],
        )

        for check in checks:
            if len(pairs) >= TARGET_PAIRS:
                break

            if hasattr(check, "model_dump"):
                check_data = check.model_dump()
            else:
                check_data = dict(check)

            pairs.append(
                {
                    "pair_id": (
                        f"pair-{len(pairs) + 1:02d}"
                    ),
                    "question_id": item["id"],
                    "sentence": check_data["sentence"],
                    "evidence": check_data["evidence"],
                    "verifier_supported": (
                        check_data["supported"]
                    ),
                    "verifier_reason": (
                        check_data["reason"]
                    ),
                    "human_supported": None,
                }
            )

        print(
            f"Collected {len(pairs)}/"
            f"{TARGET_PAIRS} pairs."
        )

    OUTPUT_FILE.write_text(
        json.dumps(
            {
                "target_pairs": TARGET_PAIRS,
                "pairs": pairs,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print(
        f"\nSaved {len(pairs)} pairs to "
        f"{OUTPUT_FILE}"
    )

    if len(pairs) < TARGET_PAIRS:
        print(
            "WARNING: Fewer than 20 pairs were collected."
        )


if __name__ == "__main__":
    main()