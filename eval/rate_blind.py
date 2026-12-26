import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BLIND_DIR = ROOT / "blind"
RATINGS_FILE = BLIND_DIR / "ratings.json"


def main() -> None:
    ratings = json.loads(
        RATINGS_FILE.read_text(encoding="utf-8")
    )

    for index, item in enumerate(ratings, start=1):
        if item["quality_rating"] is not None:
            continue

        blind_id = item["blind_id"]
        response_file = BLIND_DIR / f"{blind_id}.md"

        content = response_file.read_text(
            encoding="utf-8"
        )

        print("\n" + "=" * 80)
        print(
            f"Response {index}/{len(ratings)} "
            f"| ID: {blind_id}"
        )
        print("=" * 80)
        print(content)
        print("\n" + "-" * 80)

        while True:
            value = input(
                "Quality rating [1-5, q to quit]: "
            ).strip().lower()

            if value == "q":
                RATINGS_FILE.write_text(
                    json.dumps(ratings, indent=2),
                    encoding="utf-8",
                )
                print("Progress saved.")
                return

            if value in {"1", "2", "3", "4", "5"}:
                item["quality_rating"] = int(value)
                break

            print("Enter 1, 2, 3, 4, 5, or q.")

        # Save after every rating.
        RATINGS_FILE.write_text(
            json.dumps(ratings, indent=2),
            encoding="utf-8",
        )

    print("\nAll blind responses rated.")


if __name__ == "__main__":
    main()