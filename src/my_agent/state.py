import operator
from typing import Annotated, TypedDict

from pydantic import BaseModel


class Finding(BaseModel):
    sub_question: str
    claim: str
    url: str
    snippet: str


class SupportCheckRecord(BaseModel):
    sentence: str
    evidence: str
    supported: bool
    reason: str


class ResearchState(TypedDict):
    question: str
    sub_questions: list[str]
    findings: Annotated[list[Finding], operator.add]
    sources: dict[str, str]
    round: int
    report: str
    verdict: str
    verification_errors: list[str]
    citation_coverage: float
    support_rate: float
    support_checks: list[SupportCheckRecord]
    rewrite_count: int