import os
import re

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel

from my_agent.state import (
    ResearchState,
    SupportCheckRecord,
)
from my_agent.retry import with_exponential_backoff

load_dotenv()


class SupportCheck(BaseModel):
    supported: bool
    reason: str


def _source_numbers(report: str) -> set[int]:
    source_section = report.split("## Sources", 1)[-1]

    return {
        int(number)
        for number in re.findall(r"^\[(\d+)\]", source_section, re.MULTILINE)
    }


def _cited_sentences(report: str) -> list[str]:
    body = report.split("## Sources", 1)[0]

    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", body)
        if re.search(r"\[\d+\]", sentence)
    ]


def verify_report(state: ResearchState) -> dict:
    report = state["report"]
    errors: list[str] = []

    valid_numbers = _source_numbers(report)

    body = report.split("## Sources", 1)[0]
    used_numbers = {
        int(number)
        for number in re.findall(r"\[(\d+)\]", body)
    }

    unknown = used_numbers - valid_numbers

    if unknown:
        errors.append(
            f"Unknown citation numbers: {sorted(unknown)}"
        )

    paragraphs = [
        paragraph.strip()
        for paragraph in body.split("\n\n")
        if paragraph.strip() and not paragraph.startswith("#")
    ]

    uncited = [
        paragraph
        for paragraph in paragraphs
        if not re.search(r"\[\d+\]", paragraph)
    ]

    if uncited:
        errors.append(
            f"{len(uncited)} report paragraph(s) contain no citation."
        )

    citation_coverage = (
        (len(paragraphs) - len(uncited)) / len(paragraphs)
        if paragraphs
        else 1.0
    )

    cited_sentences = _cited_sentences(report)[:5]

    model = ChatGoogleGenerativeAI(
        model=os.environ["FAST_MODEL"],
        google_api_key=os.environ["GEMINI_API_KEY"],
    ).with_structured_output(SupportCheck)

    checks = []
    support_checks = []

    for sentence in cited_sentences:
        numbers = [
            int(number)
            for number in re.findall(r"\[(\d+)\]", sentence)
        ]

        snippets = []

        for number in numbers:
            if 1 <= number <= len(state["sources"]):
                url = list(state["sources"])[number - 1]

                snippets.extend(
                    finding.snippet
                    for finding in state["findings"]
                    if finding.url == url
                )

        evidence = "\n".join(snippets)

        check = with_exponential_backoff(
            lambda: model.invoke(
                f"""
    Sentence:
    {sentence}

    Evidence:
    {evidence}

    Does the supplied evidence support the factual claim in the sentence?

    Return supported=true only when the evidence genuinely supports it.
    Do not infer facts that are absent from the evidence.
    """
            )
        )

        checks.append(check.supported)

        support_checks.append(
            SupportCheckRecord(
                sentence=sentence,
                evidence=evidence,
                supported=check.supported,
                reason=check.reason,
            )
        )

        if not check.supported:
            errors.append(
                f"Unsupported citation: {sentence}"
            )

    support_rate = (
        sum(checks) / len(checks)
        if checks
        else 1.0
    )

    return {
        "verification_errors": errors,
        "citation_coverage": citation_coverage,
        "support_rate": support_rate,
        "support_checks": support_checks,
        "verdict": "pass" if not errors else "fail",
    }