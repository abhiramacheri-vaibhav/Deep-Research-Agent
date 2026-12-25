import json
import random
from pathlib import Path


ROOT = Path(__file__).resolve().parent
QUESTIONS_FILE = ROOT / "questions.json"

AGENT_DIR = ROOT / "results" / "agent"
BASELINE_DIR = ROOT / "results" / "baseline"

BLIND_DIR = ROOT / "blind"
MANIFEST_FILE = BLIND_DIR / "manifest.json"
RATINGS_FILE = BLIND_DIR / "ratings.json"


def read_output(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main() -> None:
    BLIND_DIR.mkdir(parents=True, exist_ok=True)

    questions = json.loads(
        QUESTIONS_FILE.read_text(encoding="utf-8")
    )

    rng = random.Random(42)

    manifest = []
    ratings = []

    for item in questions:
        agent_path = AGENT_DIR / f"{item['id']}.md"
        baseline_path = BASELINE_DIR / f"{item['id']}.txt"

        if not agent_path.exists() or not baseline_path.exists():
            continue

        candidates = [
            {
                "system": "agent",
                "content": read_output(agent_path),
            },
            {
                "system": "baseline",
                "content": read_output(baseline_path),
            },
        ]

        rng.shuffle(candidates)

        for index, candidate in enumerate(
            candidates,
            start=1,
        ):
            blind_id = f"{item['id']}-{index}"

            output_file = BLIND_DIR / f"{blind_id}.md"

            output_file.write_text(
                (
                    f"# Research Question\n\n"
                    f"{item['question']}\n\n"
                    f"# Response\n\n"
                    f"{candidate['content']}"
                ),
                encoding="utf-8",
            )

            manifest.append(
                {
                    "blind_id": blind_id,
                    "question_id": item["id"],
                    "system": candidate["system"],
                }
            )

            ratings.append(
                {
                    "blind_id": blind_id,
                    "quality_rating": None,
                }
            )

    MANIFEST_FILE.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )

    RATINGS_FILE.write_text(
        json.dumps(ratings, indent=2),
        encoding="utf-8",
    )

    print(
        f"Created {len(manifest)} blind responses "
        f"for {len(manifest) // 2} questions."
    )


if __name__ == "__main__":
    main()