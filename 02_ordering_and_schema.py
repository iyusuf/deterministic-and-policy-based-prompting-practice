from client import client
import json
from textwrap import dedent


TEXT = dedent(
    """
    Retrieval Augmented Generation (RAG) combines a retrieval system with a language
    model so answers stay grounded in a specific corpus. The retriever fetches the most
    relevant documents, and the generator produces a concise response with citations or
    references. Teams often add vector databases to improve recall, chunking strategies
    to keep context focused, and evaluation harnesses to measure precision and coverage
    before deploying the pipeline in production.
    """
)

SYSTEM_PROMPT = dedent("""
You are a comparison engine.

You MUST respond with a JSON array of objects, each with keys:
- "feature": string
- "tool_a": string
- "tool_b": string
- "winner": "A" or "B"
- "impact": one of ["low", "medium", "high"]

Rules:
- Exactly 5 objects.
- Sort the array by impact DESC: "high" first, then "medium", then "low".
- No extra keys, no markdown, no explanations.
""")


def summarize(text: str) -> dict:
    """Call the model and return parsed JSON following the strict schema."""
    user_prompt = """
Compare Open WebUI and AnythingLLM for an on-prem company-wide chatbot.
"""

    resp = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    content = resp.output[0].content[0].text
    print("Raw:", content)

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Failed to parse model output as JSON: {exc}") from exc

    return parsed


if __name__ == "__main__":
    parsed_output = summarize(TEXT)
    print("Parsed:", parsed_output)
