import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from my_agent.state import ResearchState
from my_agent.retry import with_exponential_backoff

load_dotenv()


class Plan(BaseModel):
    sub_questions: list[str] = Field(
        description="3 to 5 independently searchable research questions."
    )


def planner(state: ResearchState) -> dict:
    model = ChatGoogleGenerativeAI(
        model=os.environ["FAST_MODEL"],
        google_api_key=os.environ["GEMINI_API_KEY"],
    )

    structured_model = model.with_structured_output(Plan)

    prompt = f"""
You are planning web research for this question:

{state["question"]}

Create 3 to 5 independently searchable sub-questions.

Rules:
1. Each sub-question must investigate a distinct part of the main question.
2. Do not create overlapping sub-questions.
3. Each question must be answerable through web search.
4. At least one sub-question MUST explicitly investigate criticism,
   limitations, contradictory evidence, risks, or counter-evidence.
5. Return only the requested structured output.
"""

    plan = with_exponential_backoff(
        lambda: structured_model.invoke(prompt)
    )

    if not 3 <= len(plan.sub_questions) <= 5:
        raise ValueError("Planner must return between 3 and 5 sub-questions.")

    return {"sub_questions": plan.sub_questions}