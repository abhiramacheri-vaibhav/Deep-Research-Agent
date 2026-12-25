import uuid

import streamlit as st

from my_agent.graph import graph
from my_agent.run import initial_state


st.set_page_config(
    page_title="Deep Research Agent",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 Deep Research Agent")
st.caption(
    "Plan, research in parallel, reflect on gaps, "
    "and verify citations before returning a report."
)

question = st.text_area(
    "Research question",
    placeholder=(
        "How are mid-size banks using AI agents "
        "in fraud operations?"
    ),
    height=100,
)

run_button = st.button(
    "Research",
    type="primary",
    disabled=not question.strip(),
)

if run_button:
    thread_id = str(uuid.uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id,
        },
        "max_concurrency": 4,
        "recursion_limit": 20,
    }

    st.subheader("Progress")
    progress = st.status(
        "Starting research...",
        expanded=True,
    )

    with progress:
        for update in graph.stream(
            initial_state(question),
            config=config,
            stream_mode="updates",
        ):
            for node, values in update.items():
                if node == "planner":
                    count = len(
                        values.get("sub_questions", [])
                    )
                    st.write(
                        f"Planning complete: "
                        f"{count} sub-questions."
                    )

                elif node == "research":
                    count = len(
                        values.get("findings", [])
                    )
                    st.write(
                        f"Research branch found "
                        f"{count} findings."
                    )

                elif node == "reflect":
                    round_number = values.get("round")
                    verdict = values.get("verdict")

                    if verdict == "research":
                        gaps = len(
                            values.get(
                                "sub_questions",
                                [],
                            )
                        )
                        st.write(
                            f"Found {gaps} gap(s). "
                            f"Starting research "
                            f"round {round_number + 1}."
                        )
                    else:
                        st.write(
                            "Research coverage is "
                            "sufficient."
                        )

                elif node == "writer":
                    st.write(
                        "Drafted the research brief."
                    )

                elif node == "verify":
                    coverage = values.get(
                        "citation_coverage",
                        0,
                    )
                    support = values.get(
                        "support_rate",
                        0,
                    )
                    verdict = values.get(
                        "verdict",
                        "",
                    )

                    st.write(
                        f"Citation verification: "
                        f"{verdict.upper()} | "
                        f"coverage {coverage:.0%} | "
                        f"support {support:.0%}"
                    )

                elif node == "prepare_rewrite":
                    st.write(
                        "Verification found issues. "
                        "Rewriting once."
                    )

        progress.update(
            label="Research complete.",
            state="complete",
            expanded=False,
        )

    snapshot = graph.get_state(config)
    state = snapshot.values

    st.divider()

    st.subheader("Research Brief")
    st.markdown(state["report"])

    st.subheader("Verification")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Citation coverage",
        f"{state['citation_coverage']:.0%}",
    )
    col2.metric(
        "Support rate",
        f"{state['support_rate']:.0%}",
    )
    col3.metric(
        "Sources",
        len(state["sources"]),
    )

    with st.expander("Sources"):
        for index, (url, title) in enumerate(
            state["sources"].items(),
            start=1,
        ):
            st.markdown(
                f"[{index}] [{title}]({url})"
            )

    st.download_button(
        label="Download Markdown",
        data=state["report"],
        file_name="research-brief.md",
        mime="text/markdown",
    )

    st.caption(f"Thread ID: {thread_id}")