import json
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parent

AGENT_RESULTS = ROOT / "agent_results.json"
BASELINE_RESULTS = ROOT / "baseline_results.json"
RATINGS_FILE = ROOT / "blind" / "ratings.json"
MANIFEST_FILE = ROOT / "blind" / "manifest.json"

SUMMARY_FILE = ROOT / "summary.json"


def load_json(path: Path) -> list:
    if not path.exists():
        return []

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def average(records: list, key: str):
    values = [
        record[key]
        for record in records
        if record.get(key) is not None
    ]

    return mean(values) if values else None


def quality_scores():
    ratings = load_json(RATINGS_FILE)
    manifest = load_json(MANIFEST_FILE)

    if not ratings or not manifest:
        return {}

    rating_map = {
        item["blind_id"]: item["quality_rating"]
        for item in ratings
        if item.get("quality_rating") is not None
    }

    system_scores = {
        "agent": [],
        "baseline": [],
    }

    for item in manifest:
        rating = rating_map.get(item["blind_id"])

        if rating is not None:
            system_scores[item["system"]].append(rating)

    return {
        system: (
            mean(scores)
            if scores
            else None
        )
        for system, scores in system_scores.items()
    }


def main() -> None:
    agent = load_json(AGENT_RESULTS)
    baseline = load_json(BASELINE_RESULTS)
    quality = quality_scores()

    summary = {
        "agent": {
            "questions": len(agent),
            "average_latency_seconds": average(
                agent,
                "latency_seconds",
            ),
            "average_sources": average(
                agent,
                "sources",
            ),
            "verifier_recorded_citation_coverage": average(
                agent,
                "citation_coverage",
            ),
            "sampled_citation_support_rate": average(
                agent,
                "support_rate",
            ),
            "average_rewrites": average(
                agent,
                "rewrite_count",
            ),
            "quality_rating": quality.get("agent"),
        },
        "baseline": {
            "questions": len(baseline),
            "average_latency_seconds": average(
                baseline,
                "latency_seconds",
            ),
            "reports_with_inline_citations": sum(
                record.get("inline_citations", 0) > 0
                for record in baseline
            ),
            "citation_coverage": None,
            "broken_citation_rate": None,
            "average_sources": average(
                baseline,
                "sources",
            ),
            "quality_rating": quality.get("baseline"),
        },
    }

    SUMMARY_FILE.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()