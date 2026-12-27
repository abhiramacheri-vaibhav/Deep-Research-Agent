import json
import re
from pathlib import Path

from pydantic import BaseModel
from my_agent.models import get_local_model


ROOT = Path(__file__).resolve().parent
AGENT_RESULTS = ROOT / "agent_results.json"
OUTPUT_FILE = ROOT / "citation_coverage.json"


class FactualLabel(BaseModel):
    factual: bool


def report_sentences(report: str) -> list[str]:
    body = report.split("## Sources", 1)[0]

    # Remove Markdown headings.
    body = re.sub(
        r"^#+\s+.*$",
        "",
        body,
        flags=re.MULTILINE,
    )

    sentences = re.split(
        r"(?<=[.!?])\s+",
        body,
    )

    return [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip()) >= 20
    ]


def is_factual(sentence: str) -> bool:
    model = get_local_model().with_structured_output(
        FactualLabel
    )

    result = model.invoke(
        f"""
Classify whether this sentence contains a factual claim
that should be supported by evidence in a research report.

Return factual=true when the sentence asserts something
about the real world that could be checked against evidence.

Return factual=false for:
- headings
- pure transitions
- recommendations clearly framed as recommendations
- explicit statements of uncertainty about what is unknown
- purely structural or organizational language

Sentence:
{sentence}
"""
    )

    return result.factual


def has_citation(sentence: str) -> bool:
    return bool(
        re.search(r"\[\d+\]", sentence)
    )


def load_report(record: dict) -> str:
    path = Path(record["output_file"])

    if not path.is_absolute():
        path = ROOT.parent / path

    return path.read_text(encoding="utf-8")


def main() -> None:
    records = json.loads(
        AGENT_RESULTS.read_text(encoding="utf-8")
    )

    results = []

    total_factual = 0
    total_cited_factual = 0

    for record in records:
        report = load_report(record)
        sentences = report_sentences(report)

        factual_count = 0
        cited_factual_count = 0

        for sentence in sentences:
            if not is_factual(sentence):
                continue

            factual_count += 1

            if has_citation(sentence):
                cited_factual_count += 1

        coverage = (
            cited_factual_count / factual_count
            if factual_count
            else 1.0
        )

        total_factual += factual_count
        total_cited_factual += cited_factual_count

        results.append(
            {
                "id": record["id"],
                "factual_sentences": factual_count,
                "cited_factual_sentences": cited_factual_count,
                "citation_coverage": coverage,
            }
        )

        print(
            f"{record['id']}: "
            f"{cited_factual_count}/{factual_count} "
            f"({coverage:.1%})"
        )

    overall = (
        total_cited_factual / total_factual
        if total_factual
        else 1.0
    )

    output = {
        "questions": len(results),
        "factual_sentences": total_factual,
        "cited_factual_sentences": total_cited_factual,
        "citation_coverage": overall,
        "results": results,
    }

    OUTPUT_FILE.write_text(
        json.dumps(output, indent=2),
        encoding="utf-8",
    )

    print("\nOverall")
    print(
        f"{total_cited_factual}/{total_factual} "
        f"factual sentences cited"
    )
    print(
        f"Citation coverage: {overall:.1%}"
    )


if __name__ == "__main__":
    main()