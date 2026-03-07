"""Phase 1: Semantic JSON schema for prompt representation."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SemanticSchema(BaseModel):
    """Core schema capturing the semantic intent of a prompt."""

    intent: str = Field(
        ...,
        description="Primary action or goal the user wants accomplished",
    )
    context: str = Field(
        default="",
        description="Background information, domain, or situational details",
    )
    constraints: list[str] = Field(
        default_factory=list,
        description="Rules, limits, or requirements the output must satisfy",
    )
    output_format: str = Field(
        default="",
        description="Desired shape of the response (e.g. 'bullet list', 'JSON', 'essay')",
    )
    examples: list[str] = Field(
        default_factory=list,
        description="Concrete examples illustrating the desired output",
    )
    priority: Priority = Field(
        default=Priority.MEDIUM,
        description="Relative importance / urgency",
    )


# ---------------------------------------------------------------------------
# 20 diverse test prompts
# ---------------------------------------------------------------------------

TEST_PROMPTS: list[str] = [
    # Coding
    "Write a Python function that takes a list of integers and returns the top-k elements using a min-heap. Include type hints and a docstring.",
    "Refactor this JavaScript class to use async/await instead of callbacks, keeping the public API identical.",
    "Generate a SQL query that finds customers who placed more than 3 orders in the last 30 days, grouped by region.",
    "Create a Rust struct with serde derive macros for deserializing the following JSON config file.",
    "Write unit tests in pytest for a function that parses ISO-8601 dates with timezone offsets.",

    # Writing
    "Draft a 200-word product description for a noise-cancelling headphone aimed at remote workers. Tone: professional yet friendly.",
    "Rewrite this paragraph to be concise — keep it under 50 words without losing the key argument.",
    "Compose a formal apology email from a SaaS company to customers affected by a 4-hour outage last Tuesday.",
    "Write a short story opening (3 paragraphs) in the style of Ursula K. Le Guin set on a desert planet.",
    "Create 5 punchy taglines for a sustainable fashion brand targeting Gen Z.",

    # Analysis
    "Analyze the pros and cons of microservices vs monolith for a 10-person startup with a single product.",
    "Summarize the key findings from this research abstract and list limitations the authors did not address.",
    "Compare React, Vue, and Svelte for building a real-time dashboard — focus on performance and bundle size.",
    "Given this CSV of monthly sales data, identify seasonal trends and anomalies for Q3.",
    "Evaluate the security implications of storing JWT tokens in localStorage vs httpOnly cookies.",

    # Translation / transformation
    "Translate the following English marketing copy into neutral Latin American Spanish, preserving idioms where possible.",
    "Convert this YAML Kubernetes deployment manifest into an equivalent Helm chart with parameterized image tag and replica count.",
    "Transform this unstructured meeting transcript into structured action items with owners and deadlines.",
    "Reformat this raw JSON API response into a markdown table with columns: id, name, status, created_at.",
    "Convert this Python 2 script to Python 3, fixing print statements, integer division, and dictionary methods.",
]


# ---------------------------------------------------------------------------
# 5 ground-truth annotations
# ---------------------------------------------------------------------------

GROUND_TRUTH: list[SemanticSchema] = [
    SemanticSchema(
        intent="Write a Python function returning top-k elements from a list using a min-heap",
        context="Python programming, heap data structure",
        constraints=["Must use a min-heap", "Include type hints", "Include a docstring"],
        output_format="Python source code",
        examples=[],
        priority=Priority.MEDIUM,
    ),
    SemanticSchema(
        intent="Draft a product description for noise-cancelling headphones",
        context="E-commerce copy for remote-worker audience",
        constraints=["200 words", "Professional yet friendly tone"],
        output_format="Prose paragraph",
        examples=[],
        priority=Priority.MEDIUM,
    ),
    SemanticSchema(
        intent="Analyze microservices vs monolith architecture trade-offs",
        context="10-person startup with a single product",
        constraints=["Cover both pros and cons"],
        output_format="Structured comparison (pros/cons)",
        examples=[],
        priority=Priority.MEDIUM,
    ),
    SemanticSchema(
        intent="Translate English marketing copy to neutral Latin American Spanish",
        context="Marketing / localization",
        constraints=["Preserve idioms where possible", "Use neutral Latin American Spanish"],
        output_format="Translated text",
        examples=[],
        priority=Priority.MEDIUM,
    ),
    SemanticSchema(
        intent="Convert Python 2 script to Python 3",
        context="Legacy code migration",
        constraints=[
            "Fix print statements",
            "Fix integer division",
            "Fix dictionary methods",
        ],
        output_format="Python 3 source code",
        examples=[],
        priority=Priority.MEDIUM,
    ),
]
