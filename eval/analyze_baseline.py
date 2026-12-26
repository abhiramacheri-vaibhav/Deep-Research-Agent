import json
import re
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
RESULTS_FILE = ROOT / "baseline_results.json"


def extract_report(text: str) -> str:
    marker = "📄 RESEARCH REPORT"

    if marker in text:
        text = text.split(marker, 1)[1]

    return text.strip()


def source_urls(report: str) -> list[str]:
    urls = re.findall(
        r"https?://[^\s)>]+",
        report,
    )

    cleaned = []

    for url in urls:
        url = url.rstrip(".,;]")
        if url not in cleaned:
            cleaned.append(url)

    return cleaned


def inline_citation_numbers(report: str) -> list[int]:
    body = report.split("## Sources", 1)[0]

    return [
        int(number)
        for number in re.findall(r"\[(\d+)\]", body)
    ]


def numbered_sources(report: str) -> set[int]:
    if "## Sources" not in report:
        return set()

    source_section = report.split(
        "## Sources",
        1,
    )[1]

    return {
        int(number)
        for number in re.findall(
            r"^\s*\[(\d+)\]",
            source_section,
            re.MULTILINE,
        )
    }


def analyze_report(text: str) -> dict:
    report = extract_report(text)

    urls = source_urls(report)
    citations = inline_citation_numbers(report)
    valid_sources = numbered_sources(report)

    if citations:
        broken = [
            number
            for number in citations
            if number not in valid_sources
        ]

        broken_rate = (
            len(broken) / len(citations)
        )
    else:
        broken_rate = 0.0

    paragraphs = [
        paragraph.strip()
        for paragraph in report.split("\n\n")
        if paragraph.strip()
        and not paragraph.startswith("#")
        and "http" not in paragraph
    ]

    cited_paragraphs = [
        paragraph
        for paragraph in paragraphs
        if re.search(r"\[\d+\]", paragraph)
    ]

    citation_coverage = (
        len(cited_paragraphs) / len(paragraphs)
        if paragraphs
        else 0.0
    )

    return {
        "sources": len(urls),
        "citation_coverage": citation_coverage,
        "broken_citation_rate": broken_rate,
        "inline_citations": len(citations),
    }


def main() -> None:
    records = json.loads(
        RESULTS_FILE.read_text(encoding="utf-8")
    )

    for record in records:
        path = Path(record["output_file"])

        if not path.is_absolute():
            path = ROOT.parent / path

        metrics = analyze_report(
            path.read_text(encoding="utf-8")
        )

        record.update(metrics)

    RESULTS_FILE.write_text(
        json.dumps(records, indent=2),
        encoding="utf-8",
    )

    n = len(records)

    print("Analyzed:", n, "/ 15")

    print(
        "Average latency:",
        round(
            sum(r["latency_seconds"] for r in records)
            / n,
            2,
        ),
        "seconds",
    )

    print(
        "Average sources:",
        round(
            sum(r["sources"] for r in records)
            / n,
            2,
        ),
    )

    print(
        "Citation coverage:",
        f"{sum(r['citation_coverage'] for r in records) / n:.1%}",
    )

    print(
        "Broken-citation rate:",
        f"{sum(r['broken_citation_rate'] for r in records) / n:.1%}",
    )

    print(
        "Reports with inline numbered citations:",
        sum(
            r["inline_citations"] > 0
            for r in records
        ),
        "/",
        n,
    )


if __name__ == "__main__":
    main()