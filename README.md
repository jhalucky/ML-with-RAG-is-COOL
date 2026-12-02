# Some Acknowledgements
- I have not written this README, chatgpt has done it for me


# Agentic Research Engine

**An evidence-grounded AI research system powered by hybrid retrieval, neural reranking, adaptive search, and multi-stage answer verification.**

Agentic Research Engine is a Python-based research agent designed to answer complex questions using evidence retrieved from academic documents.

Instead of relying on a single LLM call to generate an answer, the system follows a multi-stage research workflow: it decomposes questions into focused research queries, retrieves relevant passages, evaluates evidence sufficiency, refines searches when necessary, and generates answers grounded in the retrieved material.

Generated answers then pass through citation validation and semantic verification. If unsupported claims are identified, the system can attempt an evidence-based revision before producing the final research report.

The project explores how information retrieval, neural ranking, LLM orchestration, and evidence verification can work together to build more reliable AI research systems.

---

## Table of Contents

- [Why This Project?](#why-this-project)
- [Core Capabilities](#core-capabilities)
- [System Architecture](#system-architecture)
- [Research Workflow](#research-workflow)
- [Retrieval Pipeline](#retrieval-pipeline)
- [Evidence Evaluation](#evidence-evaluation)
- [Answer Generation and Verification](#answer-generation-and-verification)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Running the Project](#running-the-project)
- [Running Tests](#running-tests)
- [Design Decisions](#design-decisions)
- [Current Limitations](#current-limitations)
- [Future Research Directions](#future-research-directions)

---

## Why This Project?

Traditional LLM-based question answering systems can generate convincing answers without establishing whether their statements are actually supported by source material.

Basic Retrieval-Augmented Generation (RAG) improves this by providing external context, but retrieving relevant documents alone does not guarantee comprehensive evidence coverage, accurate citations, or reliable conclusions.

This project investigates a more structured approach.

The research engine combines:

- Agentic question decomposition.
- Dense and sparse information retrieval.
- Reciprocal Rank Fusion.
- Neural cross-encoder reranking.
- Adaptive retrieval and query refinement.
- Evidence sufficiency evaluation.
- Source-diverse evidence selection.
- Context compression.
- Citation validation.
- Semantic claim verification.
- Feedback-driven answer revision.

The objective is not simply to generate an answer, but to build a workflow in which answers are supported by retrieved evidence and can be checked against their sources.

---

## Core Capabilities

### 1. Agentic Research Planning

Uses an LLM-powered planning stage to decompose complex research questions into smaller, focused subquestions.

Each subquestion targets a particular aspect of the original research problem, enabling more comprehensive evidence retrieval.

### 2. Hybrid Information Retrieval

Combines two retrieval approaches:

- **Dense retrieval:** Uses BGE embeddings to retrieve semantically relevant passages.
- **Sparse retrieval:** Uses BM25 to identify passages based on lexical relevance.

The individual rankings are combined using Reciprocal Rank Fusion (RRF).

### 3. Neural Reranking

Retrieved candidates are passed through a BGE cross-encoder reranker.

Unlike independent embedding similarity, cross-encoder reranking evaluates the relationship between a query and each candidate passage together.

This helps prioritize more relevant research evidence.

### 4. Adaptive Retrieval

The system evaluates whether the collected evidence adequately addresses the research question.

When evidence is insufficient, it can generate additional search queries based on identified gaps and perform another retrieval attempt.

The retrieval loop is controlled by a maximum attempt limit.

### 5. Evidence Diversity and Coverage

The evidence selector balances relevance with research subquestion coverage and source diversity.

It supports:

- A configurable maximum evidence count.
- A configurable maximum number of passages per document.
- Subquestion coverage tracking.
- Preservation of original source metadata.

This helps reduce over-reliance on a single document.

### 6. Context Compression

Before answer generation, retrieved passages are compressed using query-relevant sentence selection.

The compression component tracks estimated token reduction while preserving the original source metadata.

### 7. Evidence-Grounded Answer Generation

The generation stage uses retrieved research passages as its source of information.

It instructs the LLM to answer the question directly, avoid unsupported conclusions, and cite factual claims using document names and page references.

### 8. Citation and Semantic Verification

The generated answer goes through two verification stages:

- **Citation validation:** Checks citation references against the retrieved evidence.
- **Semantic verification:** Evaluates whether generated claims are supported by the available research passages.

### 9. Feedback-Driven Answer Revision

When verification identifies unsupported claims, the system can prepare revision feedback containing:

- The previous answer.
- Unsupported claims.
- Verification explanations.
- Citation validation results.

The generator receives this feedback along with the retrieved evidence and attempts to correct or remove unsupported statements.

The revision loop is intentionally limited to one revision.

### 10. Quota-Aware Error Handling

The system handles Gemini API quota and rate-limit failures without unnecessarily terminating the entire research workflow.

Where possible, previously retrieved evidence and partial research results are preserved.

---

## System Architecture

The application uses LangGraph to orchestrate its research workflow.

```mermaid
flowchart TD
    A([Research Question]) --> B[Research Planner]
    B --> C[Multi-Query Retrieval]

    C --> D[Dense Search + BM25]
    D --> E[Reciprocal Rank Fusion]
    E --> F[BGE Cross-Encoder Reranking]
    F --> G[Evidence Diversity Selection]

    G --> H[Evidence Sufficiency Evaluation]

    H -->|Insufficient Evidence| I[Query Refinement]
    I --> C

    H -->|Sufficient / Retry Limit Reached| J[Context Compression]
    J --> K[Answer Generation]

    K --> L[Citation Validation]
    L --> M[Semantic Verification]

    M -->|Unsupported Claims| N[Revision Feedback]
    N --> K

    M -->|Verified / Revision Limit Reached| O[Final Research Report]
    O --> P([End])
```

The workflow includes bounded adaptive retrieval and answer revision to prevent uncontrolled loops.

---

## Research Workflow

The complete research process follows these stages:

| Stage | Responsibility |
|---|---|
| Planning | Decompose the research question |
| Retrieval | Search using multiple research queries |
| Fusion | Combine dense and sparse rankings |
| Reranking | Prioritize relevant passages |
| Selection | Balance source diversity and subquestion coverage |
| Evaluation | Assess evidence sufficiency |
| Refinement | Search for missing evidence |
| Compression | Reduce unnecessary context |
| Generation | Produce an evidence-grounded answer |
| Verification | Validate citations and semantic support |
| Revision | Correct unsupported claims |
| Reporting | Produce the final research report |

---

## Retrieval Pipeline

The retrieval system combines semantic and lexical search.

**Dense Retrieval**

Model: `BAAI/bge-small-en-v1.5`

Used to identify semantically relevant research passages.

**Sparse Retrieval**

Algorithm: BM25

Used to identify passages with strong lexical relevance to the research queries.

**Rank Fusion**

Algorithm: Reciprocal Rank Fusion.

RRF combines the rankings produced by the dense and sparse retrieval systems without requiring their raw scores to be directly comparable.

**Neural Reranking**

Model: `BAAI/bge-reranker-base`

Retrieved candidates are reranked against the original research question.

This creates a multi-stage retrieval pipeline:

`Dense + BM25 → RRF → Cross-Encoder Reranking → Evidence Selection`

---

## Evidence Evaluation

Retrieval quality is not determined solely by the number of relevant passages returned.

The system includes an evidence evaluation stage that examines:

- Research subquestion coverage.
- Missing research aspects.
- Evidence sufficiency.
- Suggested additional retrieval queries.

When evidence is insufficient, the workflow can perform another retrieval attempt using refined queries.

This makes retrieval adaptive rather than entirely dependent on a single search operation.

---

## Answer Generation and Verification

The answer generator uses Gemini to synthesize the retrieved research passages.

The generated answer is then checked through two complementary mechanisms.

**Citation Validation**

Checks whether the answer's citation references correspond to available research sources.

**Semantic Verification**

Evaluates whether individual claims are supported by the retrieved evidence.

If verification identifies unsupported claims, the system prepares revision feedback and allows one controlled regeneration attempt.

The final report includes the research answer and available evaluation or verification information.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Agent orchestration | LangGraph |
| LLM | Google Gemini |
| Dense embeddings | Sentence Transformers, BGE |
| Sparse retrieval | BM25 |
| Vector database | Qdrant |
| Rank fusion | Reciprocal Rank Fusion |
| Neural reranking | BGE Cross-Encoder |
| Data processing | JSONL |
| Testing | Pytest |
| Configuration | Python dotenv |

---

## Project Structure

```text
agentic-research-engine/
│
├── src/
│   ├── agents/
│   │   ├── graph.py
│   │   ├── nodes.py
│   │   ├── planner.py
│   │   ├── state.py
│   │   ├── run.py
│   │   └── api_errors.py
│   │
│   ├── retrieval/
│   │   ├── search.py
│   │   ├── bm25_search.py
│   │   ├── hybrid_search.py
│   │   ├── reranker.py
│   │   └── evidence_selector.py
│   │
│   ├── verification/
│   │   ├── citation_validator.py
│   │   ├── semantic_verifier.py
│   │   └── evidence_sufficiency.py
│   │
│   ├── generation/
│   │   └── answer_generator.py
│   │
│   └── compression/
│       └── context_compressor.py
│
├── data/
│   └── processed/
│
├── tests/
│
├── .env.example
├── .gitignore
├── pytest.ini
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.12+
- Google Gemini API key
- Qdrant configured with the research collection
- Internet access for API requests and initial model downloads

### 1. Clone the repository

```bash
git clone https://github.com/jhalucky/agentic-research-engine.git

cd agentic-research-engine
```

### 2. Create a virtual environment

```bash
python -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
```

Configure the Qdrant connection and collection according to the retrieval configuration in `src/retrieval/search.py`.

### 5. Prepare research data

Place your processed research-document JSONL files in:

```text
data/processed/
```

Ensure the corresponding Qdrant collection has been populated and is accessible to the dense retrieval implementation.

### 6. Run the research engine

```bash
python -m src.agents.run
```

The application starts the research workflow using the configured question and generates a research report.

To inspect graph compilation and its structure:

```bash
python -m src.agents.graph
```

---

## Running Tests

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

The current development test suite contains **46 passing tests**.

Tests cover components including:

- Research planning.
- Retrieval and evidence selection.
- Context compression.
- Evidence sufficiency parsing.
- Citation validation.
- Semantic verification.
- Adaptive retrieval routing.
- API quota handling.
- Revision feedback.
- Mocked end-to-end workflow execution.

The mocked end-to-end test verifies the workflow from initial generation through failed verification, feedback-driven revision, successful re-verification, and final report generation.

Note that passing automated tests demonstrates the behavior of the tested components and workflows; it does not establish a quantitative measure of research accuracy.

---

## Design Decisions

Several engineering decisions were made to keep the system focused and controllable.

**Hybrid retrieval instead of dense retrieval alone**

Dense and sparse retrieval complement each other by capturing semantic similarity and lexical relevance.

**Reranking after candidate retrieval**

The cross-encoder evaluates candidate relevance after the initial retrieval stage rather than being used to search the entire corpus.

**Bounded adaptive retrieval**

The research workflow limits retrieval attempts to avoid uncontrolled repeated searches.

**Original evidence preservation**

Compression is applied to the generation context, while original retrieved passages remain available for citation and verification.

**Controlled answer revision**

The system allows one revision attempt rather than repeatedly generating answers without a clear stopping condition.

**Quota-aware execution**

API quota failures are handled explicitly so partial research results can be retained.

---

## Current Limitations

This project is an ongoing exploration of evidence-grounded agentic research systems. Some limitations remain:

- Evidence selection and context compression use lightweight lexical techniques.
- Research quality depends on the coverage and quality of the available document collection.
- Citation validation does not independently establish that a source's content proves a claim.
- Semantic verification is itself an LLM-based evaluation and can make mistakes.
- Revision uses the already retrieved evidence rather than automatically acquiring new evidence.
- Quantitative retrieval and answer-quality benchmarks have not yet been established.

These limitations are important when interpreting generated research reports.

---

## Future Research Directions

The current architecture is intentionally kept focused.

Future improvements will prioritize measurable research quality rather than unnecessary infrastructure expansion.

Potential research directions include:

- Multi-document synthesis.
- Contradictory evidence detection.
- Critical analysis of research methodologies.
- Research gap identification.
- Retrieval and ranking benchmarks.
- Citation correctness and answer faithfulness evaluation.

Custom model training or fine-tuning will be considered only when evaluation identifies a specific weakness that existing models cannot adequately address.

---

## Project Status

**Core architecture: Feature-complete**

The current implementation includes the research planning, hybrid retrieval, adaptive evidence acquisition, answer generation, verification, and controlled revision workflow.

Automated test suite: **46 passing tests**.

The next development focus is evaluating and improving actual research quality.

---

## Author

**Lucky Jha**

Computer Science Engineering | AI / ML Engineering

- GitHub: [@jhalucky](https://github.com/jhalucky)

---

*Built to explore how retrieval systems, neural ranking, agentic workflows, and evidence verification can make AI-powered research more reliable.*