import argparse
import uuid

from my_agent.graph import graph


def initial_state(question: str) -> dict:
    return {
        "question": question,
        "sub_questions": [],
        "findings": [],
        "sources": {},
        "round": 0,
        "report": "",
        "verdict": "",
        "verification_errors": [],
        "citation_coverage": 0.0,
        "support_rate": 0.0,
        "support_checks": [],
        "rewrite_count": 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Deep Research Agent"
    )
    parser.add_argument(
        "question",
        help="Research question to investigate.",
    )
    parser.add_argument(
        "--thread-id",
        default=None,
        help="Optional thread ID for persistence.",
    )

    args = parser.parse_args()

    thread_id = args.thread_id or str(uuid.uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id,
        },
        "max_concurrency": 4,
        "recursion_limit": 20,
    }

    print(f"Thread ID: {thread_id}")

    for update in graph.stream(
        initial_state(args.question),
        config=config,
        stream_mode="updates",
    ):
        for node, values in update.items():
            print(f"\n[{node}]")

            if node == "planner":
                print(
                    "Planned "
                    f"{len(values.get('sub_questions', []))} "
                    "sub-questions."
                )

            elif node == "research":
                print(
                    "Extracted "
                    f"{len(values.get('findings', []))} findings."
                )

            elif node == "reflect":
                print(
                    f"Round: {values.get('round')} | "
                    f"Decision: {values.get('verdict')}"
                )

            elif node == "writer":
                print("Drafted research report.")

            elif node == "verify":
                print(
                    f"Verdict: {values.get('verdict')} | "
                    f"Citation coverage: "
                    f"{values.get('citation_coverage', 0):.1%} | "
                    f"Support rate: "
                    f"{values.get('support_rate', 0):.1%}"
                )

            elif node == "prepare_rewrite":
                print("Preparing one citation-correction rewrite.")

    snapshot = graph.get_state(config)
    state = snapshot.values

    print("\n" + "=" * 60)
    print("FINAL REPORT")
    print("=" * 60)
    print(state["report"])

    print("\n" + "=" * 60)
    print("RUN METRICS")
    print("=" * 60)
    print(f"Thread ID: {thread_id}")
    print(f"Research rounds: {state['round']}")
    print(f"Sources: {len(state['sources'])}")
    print(
        f"Citation coverage: "
        f"{state['citation_coverage']:.1%}"
    )
    print(
        f"Support rate: "
        f"{state['support_rate']:.1%}"
    )
    print(f"Rewrites: {state['rewrite_count']}")


if __name__ == "__main__":
    main()