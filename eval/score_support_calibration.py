import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PAIRS_FILE = ROOT / "support_calibration_pairs.json"


def main() -> None:
    data = json.loads(
        PAIRS_FILE.read_text(encoding="utf-8")
    )

    pairs = [
        pair
        for pair in data["pairs"]
        if pair["human_supported"] is not None
    ]

    if not pairs:
        raise RuntimeError(
            "No human labels found."
        )

    agreements = sum(
        pair["human_supported"]
        == pair["verifier_supported"]
        for pair in pairs
    )

    rate = agreements / len(pairs)

    print("Pairs labeled:", len(pairs))
    print("Agreements:", agreements)
    print(
        "Verifier-human agreement:",
        f"{rate:.1%}",
    )


if __name__ == "__main__":
    main()