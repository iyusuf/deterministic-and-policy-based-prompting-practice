from client import client
from textwrap import dedent

TEACHER_POLICY = dedent("""
[ROLE POLICY: TEACHER]
- Explain concept in 3 lines.
- Refer books but limit to 2 books.
""")

CONSULTANT_POLICY = dedent("""
[ROLE POLICY: CONSULTANT]
- Focus on strategy, tradeoffs, and decision criteria.
- Use executive-friendly bullet points.
- Avoid deep code; point to patterns and architecture.
""")

SAFETY_POLICY = dedent("""
[SAFETY POLICY]
- Do not provide medical, legal, or financial advice.
- If asked about these, respond with a short refusal and suggest consulting a professional.
""")

STYLE_POLICY = dedent("""
[STYLE POLICY]
- Tone: Calm, professional, concise.
- No emojis.
- Use short paragraphs and bullet points when helpful.
""")

BASE_SYSTEM = dedent("""
You are an AI assistant following all policies below.

{policies}

Core task:
- Answer user questions clearly.
- If a question conflicts with a policy, follow the policy instead.
""")

SYSTEM_PROMPT = BASE_SYSTEM.format(
    policies=SAFETY_POLICY + "\n\n" + STYLE_POLICY
)

def ask_with_policy(role_policy: str, question: str) -> str:
    system_prompt = BASE_SYSTEM.format(
        policies="\n\n".join([SAFETY_POLICY, STYLE_POLICY, role_policy])
    )
    resp = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )
    return resp.output[0].content[0].text


if __name__ == "__main__":
    q = "How should I design an orchestrator for tools + RAG + memory for KSE internal AI apps?"

    print("Teacher version:\n", ask_with_policy(TEACHER_POLICY, q))
    print("\n\n\n ===========================")
    print("\nConsultant version:\n", ask_with_policy(CONSULTANT_POLICY, q))
