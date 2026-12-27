import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from my_agent.state import ResearchState
from my_agent.retry import with_exponential_backoff

load_dotenv()


def _number_sources(
    state: ResearchState,
) -> tuple[dict[str, int], dict[str, str]]:
    urls: list[str] = []
    titles: dict[str, str] = {}

    for finding in state["findings"]:
        if finding.url not in urls:
            urls.append(finding.url)

        titles.setdefault(finding.url, finding.url)

    numbers = {
        url: index
        for index, url in enumerate(urls, start=1)
    }

    return numbers, titles


def write_report(state: ResearchState) -> dict:
    source_numbers, titles = _number_sources(state)

    findings_text = "\n\n".join(
        (
            f"Source [{source_numbers[finding.url]}]\n"
            f"Claim: {finding.claim}\n"
            f"Supporting snippet: {finding.snippet}\n"
            f"URL: {finding.url}"
        )
        for finding in state["findings"]
    )

    source_list = "\n".join(
        f"[{number}] {url}"
        for url, number in source_numbers.items()
    )

    model = ChatGoogleGenerativeAI(
        model=os.environ["LLM_MODEL"],
        google_api_key=os.environ["GEMINI_API_KEY"],
    )

    rewrite_feedback = ""

    if state.get("verification_errors"):
        rewrite_feedback = (
            "\n\nThis is a rewrite after citation verification failed.\n"
            "Fix every issue below without introducing unsupported claims:\n"
            + "\n".join(
                f"- {error}"
                for error in state["verification_errors"]
            )
        )

    prompt = f"""
Write a 600 to 1,000 word Markdown research brief answering:

{state["question"]}

Use ONLY the supplied findings.

Citation rules:
- Every factual sentence must end with one or more citations such as [1].
- Use only citation numbers supplied below.
- Never invent a citation number.
- A citation must refer to a finding that actually supports the sentence.
- Do not cite general analysis or clearly stated uncertainty as fact.
- Preserve uncertainty and limitations in the evidence.
- Do not overgeneralize beyond what a source supports.

Required structure:
# Title

## Executive Summary

## Key Findings

## Analysis

## What we don't know

Finish with the exact Sources section supplied below.

Findings:
{findings_text}

Sources:
{source_list}

{rewrite_feedback}
"""

    response = with_exponential_backoff(
        lambda: model.invoke(prompt)
    )

    if isinstance(response.content, str):
        report = response.content.strip()
    else:
        report = "\n".join(
            block.get("text", "")
            for block in response.content
            if isinstance(block, dict) and block.get("text")
        ).strip()

    # Python, rather than the model, owns the final source list.
    if "## Sources" in report:
        report = report.split("## Sources", 1)[0].rstrip()

    report += f"\n\n## Sources\n{source_list}\n"

    return {
        "report": report,
        "sources": {
            url: titles[url]
            for url in source_numbers
        },
        "rewrite_count": state.get("rewrite_count", 0),
    }