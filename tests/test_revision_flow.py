
from src.agents.graph import (
    MAX_REVISIONS,
    revision_node,
    should_revise,
)


def test_revision_feedback_contains_unsupported_claims():
    state = {
        "answer": "RAG always eliminates hallucinations.",
        "semantic_verification": {
            "claims": [
                {
                    "claim": "RAG always eliminates hallucinations.",
                    "verdict": "UNSUPPORTED",
                    "reason": "The evidence does not establish this.",
                },
                {
                    "claim": "RAG retrieves external evidence.",
                    "verdict": "SUPPORTED",
                    "reason": "Supported by the retrieved paper.",
                },
            ]
        },
        "citation_validation": {"all_valid": False},
        "revision_count": 0,
    }

    result = revision_node(state)
    feedback = result["revision_feedback"]

    assert len(feedback["failed_claims"]) == 1
    assert (
        feedback["failed_claims"][0]["claim"]
        == "RAG always eliminates hallucinations."
    )
    assert feedback["previous_answer"] == state["answer"]


def test_revision_feedback_preserves_citation_results():
    citation_results = {
        "all_valid": False,
        "invalid_citations": ["Unknown Paper, page 10"],
    }

    state = {
        "answer": "Research answer.",
        "semantic_verification": {"claims": []},
        "citation_validation": citation_results,
        "revision_count": 0,
    }

    result = revision_node(state)

    assert (
        result["revision_feedback"]["citation_validation"]
        == citation_results
    )


def test_revision_limit_is_enforced():
    state = {
        "verification_passed": False,
        "revision_count": MAX_REVISIONS,
        "llm_unavailable": False,
        "errors": [],
    }

    assert should_revise(state) == "finish"


def test_revision_is_allowed_when_limit_not_reached():
    state = {
        "verification_passed": False,
        "revision_count": 0,
        "llm_unavailable": False,
        "errors": [],
    }

    assert should_revise(state) == "revise"


def test_successful_verification_skips_revision():
    state = {
        "verification_passed": True,
        "revision_count": 0,
        "llm_unavailable": False,
        "errors": [],
    }

    assert should_revise(state) == "finish"
