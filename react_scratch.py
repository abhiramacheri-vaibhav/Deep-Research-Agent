import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from tavily import TavilyClient

load_dotenv()

MAX_STEPS = 6

WEB_SEARCH = {
    "name": "web_search",
    "description": "Search the web for current information.",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query.",
            }
        },
        "required": ["query"],
    },
}


def web_search(
    query: str | None = None,
    queries: list[str] | None = None,
) -> dict:
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

    if query:
        search_query = query
    elif queries:
        search_query = " ".join(queries)
    else:
        raise ValueError("web_search requires 'query' or 'queries'")

    return client.search(query=search_query, max_results=5)


def main() -> None:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    model = os.environ["FAST_MODEL"]

    question = (
        "What are the most important recent developments in AI agents, "
        "and what evidence supports them?"
    )

    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=question)],
        )
    ]

    config = types.GenerateContentConfig(
        temperature=0,
        tools=[types.Tool(function_declarations=[WEB_SEARCH])],
    )

    for step in range(1, MAX_STEPS + 1):
        print(f"\n--- Step {step} ---")

        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=config,
        )

        candidate = response.candidates[0]
        model_content = candidate.content
        contents.append(model_content)

        function_calls = [
            part.function_call
            for part in model_content.parts
            if part.function_call
        ]

        if not function_calls:
            print("\nFinal answer:")
            print(response.text)
            return

        for call in function_calls:
            print(f"Tool call: {call.name}")
            print(f"Arguments: {dict(call.args)}")

            if call.name != "web_search":
                raise ValueError(f"Unknown tool: {call.name}")

            result = web_search(**dict(call.args))
            print(f"Tool result: {len(result.get('results', []))} results")

            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_function_response(
                            name=call.name,
                            response={"result": result},
                        )
                    ],
                )
            )

    print(f"\nStopped after {MAX_STEPS} steps.")


if __name__ == "__main__":
    main()