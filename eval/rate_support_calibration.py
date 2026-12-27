import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PAIRS_FILE = ROOT / "support_calibration_pairs.json"


def main() -> None:
    data = json.loads(
        PAIRS_FILE.read_text(encoding="utf-8")
    )

    pairs = data["pairs"]

    for index, pair in enumerate(
        pairs,
        start=1,
    ):
        if pair["human_supported"] is not None:
            continue

        print("\n" + "=" * 80)
        print(
            f"Pair {index}/{len(pairs)} "
            f"| {pair['pair_id']}"
        )
        print("=" * 80)

        print("\nCLAIMED SENTENCE:\n")
        print(pair["sentence"])

        print("\nSUPPLIED EVIDENCE:\n")
        print(pair["evidence"])

        print("\n" + "-" * 80)

        while True:
            value = input(
                "Does the evidence support the sentence? "
                "[y/n/q]: "
            ).strip().lower()

            if value == "q":
                PAIRS_FILE.write_text(
                    json.dumps(
                        data,
                        indent=2,
                    ),
                    encoding="utf-8",
                )

                print("Progress saved.")
                return

            if value in {"y", "n"}:
                pair["human_supported"] = (
                    value == "y"
                )
                break

            print("Enter y, n, or q.")

        PAIRS_FILE.write_text(
            json.dumps(
                data,
                indent=2,
            ),
            encoding="utf-8",
        )

    print("\nAll calibration pairs labeled.")


if __name__ == "__main__":
    main()