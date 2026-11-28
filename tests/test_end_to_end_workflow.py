
import src.agents.graph as graph_module


def test_complete_research_workflow_with_one_revision(monkeypatch):
    generation_calls = []
    verification_calls = []

    # Mock research planning.
    def mock_planner(state):
        return {
            "research_plan": [
                "RAG architecture",
                "RAG factual reliability",
                "RAG limitations",
            ]
        }

    # Mock retrieval while preserving source metadata.
    def mock_retrieval(state):
        return {
            "retrieved_chunks": [
                {
                    "document_id": "paper-1",
                    "document_name": "rag_research.pdf",
                    "page_number": 5,
                    "chunk_index": 2,
                    "text": (
                        "RAG retrieves external evidence to "
                        "help language models produce grounded answers."
                    ),
                }
            ],
            "retrieval_attempts": 1,
        }

    # Mock successful evidence evaluation.
    def mock_evidence_evaluation(state):
        return {
            "evidence_sufficient": True,
            "evidence_evaluation_failed": False,
            "evidence_evaluation": {
                "sufficient": True,
                "coverage_score": 0.9,
                "missing_aspects": [],
            },
        }

    # First generation is intentionally flawed.
    # Second generation must receive revision feedback.
    def mock_generation(state):
        feedback = state.get("revision_feedback")

        generation_calls.append(feedback)

        if feedback is None:
            answer = (
                "RAG completely eliminates all hallucinations."
            )
        else:
            assert feedback["previous_answer"] == (
                "RAG completely eliminates all hallucinations."
            )

            assert len(feedback["failed_claims"]) == 1

            assert (
                feedback["failed_claims"][0]["claim"]
                == "RAG completely eliminates all hallucinations."
            )

            answer = (
                "RAG retrieves external evidence to improve "
                "grounding, but it does not completely eliminate "
                "hallucinations."
            )

        return {"answer": answer}

    # Mock semantic and citation verification.
    def mock_verification(state):
        verification_calls.append(state["answer"])

        if "does not completely eliminate" in state["answer"]:
            return {
                "verification_passed": True,
                "citation_validation": {"all_valid": True},
                "semantic_verification": {
                    "claims": [
                        {
                            "claim": (
                                "RAG retrieves external evidence."
                            ),
                            "verdict": "SUPPORTED",
                            "reason": "Supported by retrieved evidence.",
                        }
                    ]
                },
            }

        return {
            "verification_passed": False,
            "citation_validation": {"all_valid": False},
            "semantic_verification": {
                "claims": [
                    {
                        "claim": (
                            "RAG completely eliminates all hallucinations."
                        ),
                        "verdict": "UNSUPPORTED",
                        "reason": (
                            "The retrieved evidence does not establish "
                            "complete elimination of hallucinations."
                        ),
                    }
                ]
            },
        }

    # Replace external-service-dependent nodes.
    monkeypatch.setattr(
        graph_module, "planner_node", mock_planner
    )
    monkeypatch.setattr(
        graph_module, "retrieval_node", mock_retrieval
    )
    monkeypatch.setattr(
        graph_module, "evidence_evaluation_node",
        mock_evidence_evaluation,
    )
    monkeypatch.setattr(
        graph_module, "generation_node", mock_generation
    )
    monkeypatch.setattr(
        graph_module, "verification_node", mock_verification
    )

    # Build a fresh graph using the mocked nodes.
    test_graph = graph_module.build_research_graph()

    result = test_graph.invoke({
        "question": "How does RAG improve factual reliability?"
    })

    # Verify the complete execution sequence.
    assert len(generation_calls) == 2
    assert generation_calls[0] is None
    assert generation_calls[1] is not None

    assert len(verification_calls) == 2

    assert result["revision_count"] == 1
    assert result["verification_passed"] is True

    assert "does not completely eliminate" in result["answer"]

    assert "Status: Verified" in result["final_report"]
    assert result["answer"] in result["final_report"]
