from client import client
import json
from textwrap import dedent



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


def summarize() -> dict:
    """Call the model and return parsed JSON following the strict schema."""
    
    user_prompt = """
                    Design a new CAIO OS dashboard layout.
                    """

    resp = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    print("Raw:", content)

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Failed to parse model output as JSON: {exc}") from exc

    return parsed


if __name__ == "__main__":
    parsed_output = summarize()
    print("Parsed:", parsed_output)
