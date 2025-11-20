from client import client
import json
from textwrap import dedent



SYSTEM_PROMPT = dedent("""
You are a Backlog Structuring Engine. Always return JSON only.

Schema:
{
  "title": "string",
  "description": "string",
  "why_it_matters": "string",
  "acceptance_criteria": ["string", ...]
}

Rules:
- 4 to 6 acceptance_criteria items.
- No markdown, no extra keys.
""")


def to_backlog_item(task_description: str) -> dict:
    resp = client.responses.create(
        model="gpt-5.1",
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": task_description},
        ],
    )
    return json.loads(resp.output[0].content[0].text)


if __name__ == "__main__":
    item = to_backlog_item("Learn deterministic prompting.")
    print(json.dumps(item, indent=2))
