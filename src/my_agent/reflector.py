import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from my_agent.state import ResearchState
from my_agent.retry import with_exponential_backoff

load_dotenv()


class Reflection(BaseModel):
    gaps: list[str] = Field(
        description="Specific research questions needed to fill important gaps."
    )
    done: bool = Field(
        description="True when the existing research is sufficient."
    )


def reflect(state: ResearchState) -> dict:
    model = ChatGoogleGenerativeAI(
        model=os.environ["FAST_MODEL"],
        google_api_key=os.environ["GEMINI_API_KEY"],
    ).with_structured_output(Reflection)

    findings_text = "\n".join(
        f"- {finding.claim} ({finding.url})"
        for finding in state["findings"]
    )

    prompt = f"""
Original research question:
{state["question"]}

Current findings:
{findings_text}

Evaluate whether these findings are sufficient for a balanced,
well-supported research brief.

Rules:
- Identify only important gaps that materially affect the answer.
- Do not request more research for minor details.
- Gaps must be independently searchable questions.
- Consider missing evidence, competing viewpoints, limitations,
  counter-evidence, and important aspects of the original question.
- Return at most 3 gaps.
- Set done=true when the remaining gaps are minor.
"""

    reflection = with_exponential_backoff(
        lambda: model.invoke(prompt)
    )

    return {
        "sub_questions": reflection.gaps[:3],
        "round": state["round"] + 1,
        "verdict": "done" if reflection.done else "research",
    }