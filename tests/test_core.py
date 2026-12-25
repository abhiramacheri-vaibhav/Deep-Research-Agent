from my_agent.graph import (
    prepare_rewrite,
    route_after_reflection,
    route_after_verification,
)
from my_agent.researcher import _filter_results
from my_agent.writer import _number_sources
from my_agent.state import Finding


def test_filter_results_deduplicates_urls():
    results = [
        {
            "url": "https://example.com/a",
            "content": "A" * 150,
        },
        {
            "url": "https://example.com/a",
            "content": "B" * 150,
        },
    ]

    filtered = _filter_results(results)

    assert len(filtered) == 1


def test_filter_results_caps_domain_at_two():
    results = [
        {
            "url": f"https://example.com/{i}",
            "content": "A" * 150,
        }
        for i in range(3)
    ]

    filtered = _filter_results(results)

    assert len(filtered) == 2


def test_filter_results_drops_short_content():
    results = [
        {
            "url": "https://example.com/a",
            "content": "Too short",
        }
    ]

    assert _filter_results(results) == []


def test_number_sources_deduplicates_urls():
    state = {
        "findings": [
            Finding(
                sub_question="Q1",
                claim="Claim 1",
                url="https://example.com/a",
                snippet="Evidence 1",
            ),
            Finding(
                sub_question="Q2",
                claim="Claim 2",
                url="https://example.com/a",
                snippet="Evidence 2",
            ),
            Finding(
                sub_question="Q3",
                claim="Claim 3",
                url="https://example.com/b",
                snippet="Evidence 3",
            ),
        ]
    }

    numbers, _ = _number_sources(state)

    assert numbers == {
        "https://example.com/a": 1,
        "https://example.com/b": 2,
    }


def test_reflection_routes_to_research():
    state = {
        "verdict": "research",
        "round": 1,
        "sub_questions": ["What evidence is missing?"],
    }

    assert route_after_reflection(state) == "research_again"


def test_reflection_stops_at_round_two():
    state = {
        "verdict": "research",
        "round": 2,
        "sub_questions": ["What evidence is missing?"],
    }

    assert route_after_reflection(state) == "done"


def test_verification_pass_routes_to_end():
    assert route_after_verification(
        {
            "verdict": "pass",
            "rewrite_count": 0,
        }
    ) == "pass"


def test_verification_failure_gets_one_rewrite():
    assert route_after_verification(
        {
            "verdict": "fail",
            "rewrite_count": 0,
        }
    ) == "rewrite"


def test_verification_failure_stops_after_rewrite():
    assert route_after_verification(
        {
            "verdict": "fail",
            "rewrite_count": 1,
        }
    ) == "stop"


def test_prepare_rewrite_increments_counter():
    assert prepare_rewrite(
        {"rewrite_count": 0}
    ) == {"rewrite_count": 1}