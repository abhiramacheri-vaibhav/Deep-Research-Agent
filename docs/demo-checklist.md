# Demo Checklist

## Before Recording

- Confirm Gemini and Tavily API access.
- Confirm Streamlit launches successfully.
- Confirm LangSmith tracing is working if traces will be shown.
- Close unrelated browser tabs and terminal windows.
- Use a clean browser window.
- Prepare the demo research question.

## Demo Question

How are mid-size banks using AI agents in fraud operations?

## Recording Flow

Target length: 60–90 seconds.

1. Show the research question in the Streamlit UI.
2. Click **Research**.
3. Show the planner creating multiple sub-questions.
4. Show parallel research progress.
5. Show the reflector either accepting coverage or finding gaps.
6. Show citation verification.
7. Show the completed research brief.
8. Briefly scroll through numbered inline citations.
9. Expand **Sources**.
10. Show citation coverage and support-rate metrics.
11. Show the **Download Markdown** button.

## Key Points to Mention

- The planner creates 3–5 independently searchable questions.
- One question deliberately looks for counter-evidence.
- Researchers execute in parallel using LangGraph `Send`.
- Reflection can trigger more research, but the workflow is capped at two rounds.
- Source numbers are assigned in Python rather than invented by the model.
- The verifier checks citation validity and source support.
- A failed report can be rewritten only once.
- Progress streams live to the UI.

## After Recording

- Verify the recording is readable at normal playback speed.
- Trim dead time at the beginning and end.
- Export the final GIF or video.
- Add the media to the README.