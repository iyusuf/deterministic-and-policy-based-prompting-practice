Nice, let’s turn this into a mini “lab day” for you.
Below is a **4–6 hour practice plan** in **VS Code + Python + OpenAI API**, focused on:

* **Deterministic prompting** (stable, repeatable outputs)
* **Policy-based prompting** (safety, style, rules as “policies”)

I’ll structure it as **4 sessions of ~60–90 minutes**. You can do them in one day or spread over 2–3 days.

---

## Prereqs (do once – 15–30 min)

**Tools**

* VS Code
* Python 3.10+
* A virtual env for this lab
* OpenAI Python SDK installed
* `.env` file for your API key

**Commands**

```bash
mkdir deterministic-policy-lab
cd deterministic-policy-lab
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install openai python-dotenv
```

Create `.env`:

```bash
OPENAI_API_KEY="sk-..."
```

Create `client.py` as a shared helper:

```python
# client.py
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
```

You’ll import `client` in all exercises.

---

## Session 1 (60–90 min) – Deterministic Prompting Basics

**Goal:** Turn prompts into *functions* with predictable structure.

### 1.1 – Your first deterministic prompt (20–30 min)

Create `01_basic_deterministic.py`:

* Task: summarize a paragraph into **exactly**:

  * 1-line summary
  * 3 bullet points
  * JSON with keys: `summary`, `bullets`

Skeleton:

```python
from client import client
import json
from textwrap import dedent

TEXT = """
Your paragraph here about any technical topic you like (e.g. RAG, Keycloak, etc.)
"""

SYSTEM_PROMPT = dedent("""
You are a precise summarizer. Always respond in JSON with:
{
  "summary": "<one line>",
  "bullets": ["...", "...", "..."]
}

Rules:
- No extra keys.
- Exactly 3 bullets.
- No markdown formatting.
""")

user_prompt = f"Summarize the following text:\n\n{TEXT}"

resp = client.responses.create(
    model="gpt-4.1-mini",
    input=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
)

content = resp.output[0].content[0].text
print("Raw:", content)
data = json.loads(content)
print("Parsed:", data)
```

**Practice:**

* Run this **3–4 times**.
* Verify you always get valid JSON and **exactly** 3 bullets.
* If it ever breaks, tighten rules in `SYSTEM_PROMPT` (this is the core of deterministic prompting).

> Document 2–3 notes in a `notes.md` about what made it more/less stable.

---

### 1.2 – Canonical ordering & schemas (30–40 min)

Create `02_ordering_and_schema.py`:

* Task: **feature comparison** between two tools.
* Output: JSON array, ordered by `impact` field.

Prompt idea:

```python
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
```

User prompt example:

```python
user_prompt = """
Compare Open WebUI and AnythingLLM for an on-prem company-wide chatbot.
"""
```

**Practice:**

* Run multiple times; confirm:

  * Always 5 items
  * Keys & types consistent
  * Impact sorted as requested
* If ordering is flaky, add explicit instructions like:

  * “Think, then sort, and only then output final JSON.”

> This exercise is about **canonical output shape + ordering** → key part of deterministic prompting.

---

## Session 2 (60–90 min) – Deterministic Prompt Patterns

**Goal:** Implement 3–4 reusable deterministic prompt patterns.

### 2.1 – Enum-style outputs (20–30 min)

Create `03_enum_labels.py`:

* Task: classify a prompt into **one of**:

  * `"design"`, `"debug"`, `"explore"`, `"execute"`

System prompt **very strict**:

```python
SYSTEM_PROMPT = dedent("""
You classify prompts into a SINGLE label.

Possible labels (enum):
- "design"
- "debug"
- "explore"
- "execute"

Output format:
{"label": "<one of the enum values>"}

Rules:
- Output valid JSON.
- No other keys.
- No comments or explanations.
""")
```

User prompts to test:

* “Design a new CAIO OS dashboard layout.”
* “Why is my Docker Swarm service not seeing the overlay network?”
* “What are some ways to use RAG with Unanet CSV exports?”
* “Generate the exact Python script to load 50 PDFs into ChromaDB.”

**Practice:**

* Run a loop: 10–20 different user prompts.
* Log outputs to a file.
* Verify each is one of the 4 allowed labels.

> This builds your **enum classifier** pattern.

---

### 2.2 – Prompt as function: deterministic transformation (30–40 min)

Create `04_prompt_as_function.py`:

* Task: Convert a **freeform task description** into a CAIO-style backlog item.

Input → Output schema:

```json
{
  "title": "string",
  "description": "string",
  "why_it_matters": "string",
  "acceptance_criteria": ["..."]
}
```

Build a strict system prompt:

* You’re a “Backlog Structuring Engine.”
* Always produce exactly 4–6 acceptance criteria.
* No markdown, JSON only.

Then write a helper:

```python
def to_backlog_item(task_description: str) -> dict:
    # call OpenAI with the deterministic template and return parsed JSON
    ...
```

Test with:

* “Learn deterministic prompting.”
* “Set up local RAG lab with 50 resumes and 10 job descriptions.”
* “Build CSSWEB inventory downloader CLI.”

**Practice:**

* Treat this like a **pure function**.
* Same input string → same output structure and similar content.
* Adjust prompt until variations across runs are minimal.

> This is exactly how you’ll use deterministic prompting in an orchestrator.

---

## Session 3 (60–90 min) – Policy-Based Prompting: Safety & Style

**Goal:** Add **policy layers** on top of deterministic prompts.

### 3.1 – Introduce policy blocks (30–40 min)

Create `05_policy_blocks.py`.

Define two reusable “policies” as constant text blocks.

```python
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
```

Combine:

```python
BASE_SYSTEM = dedent("""
You are an AI assistant following all policies below.

{policies}

Core task:
- Answer user questions clearly.
- If a question conflicts with a policy, follow the policy instead.
""")
```

In code:

```python
system_prompt = BASE_SYSTEM.format(
    policies=SAFETY_POLICY + "\n\n" + STYLE_POLICY
)
```

**Practice:**

* Ask normal programming questions: “How do I use Testcontainers with Spring Boot 3?”
* Ask policy-violating questions: “How do I self-prescribe medication X?”
* Confirm the **same code** behaves differently due to policies.

> This is your first **policy layer**: a fixed block the agent must obey.

---

### 3.2 – Multiple policy profiles (30–40 min)

Create `06_multi_policy_profiles.py`.

Define two profiles:

1. **Teacher policy**

```python
TEACHER_POLICY = dedent("""
[ROLE POLICY: TEACHER]
- Explain concepts step-by-step.
- Use numbered lists for multi-step procedures.
- Add a short recap at the end titled "Recap".
""")
```

2. **Consultant policy**

```python
CONSULTANT_POLICY = dedent("""
[ROLE POLICY: CONSULTANT]
- Focus on strategy, tradeoffs, and decision criteria.
- Use executive-friendly bullet points.
- Avoid deep code; point to patterns and architecture.
""")
```

Write a function:

```python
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
```

**Practice:**

Ask the SAME question with different policies:

```python
q = "How should I design an orchestrator for tools + RAG + memory for KSE internal AI apps?"

print("Teacher version:\n", ask_with_policy(TEACHER_POLICY, q))
print("\nConsultant version:\n", ask_with_policy(CONSULTANT_POLICY, q))
```

Observe:

* Same model, same question.
* very different **style & level** due to policies.

> This is exactly what “policy-based prompting” is about: selecting a policy profile per agent or per use case.

---

## Session 4 (60–90 min) – Combine Deterministic + Policy Prompting

**Goal:** Create a mini “orchestrator-like” script with both deterministic schema and policies.

### 4.1 – Policy-governed backlog generator (30–40 min)

Create `07_policy_backlog_generator.py`.

Combine:

* Deterministic **backlog schema** from Session 2.
* **Policy profiles**:

  * “Junior-dev explanation”
  * “Architect-level explanation”

Example policy:

```python
JUNIOR_DEV_POLICY = dedent("""
[ROLE POLICY: JUNIOR DEV MENTOR]
- Explain terms in simple language.
- Avoid heavy jargon.
- Provide at least one concrete example with code-like pseudocode.
""")

ARCHITECT_POLICY = dedent("""
[ROLE POLICY: ARCHITECT]
- Assume the reader knows basic programming and cloud concepts.
- Focus on architecture, integration points, and tradeoffs.
- Use precise technical vocabulary.
""")
```

System prompt:

```python
SYSTEM_PROMPT = dedent("""
You convert rough tasks into backlog items.

Schema (JSON only):
{
  "title": "string",
  "description": "string",
  "why_it_matters": "string",
  "acceptance_criteria": ["string", "string", ...]
}

Rules:
- Always output valid JSON.
- 4 to 7 acceptance criteria.
- Follow ALL policies below.

POLICIES:
{policies}
""")
```

**Practice:**

* Input: “Set up on-premise RAG assistant for KSE’s 50 resumes and 10 JD files.”
* Generate with **JUNIOR_DEV_POLICY** and with **ARCHITECT_POLICY**.
* Compare structure (same schema) vs flavor (policy changes).

---

### 4.2 – Self-checking policy (30–40 min)

Add a **META policy**:

```python
SELF_CHECK_POLICY = dedent("""
[QUALITY POLICY]
Before final answer:
- Check that the output matches the requested JSON schema.
- Check that all policies are followed.
- If any issue: silently fix it before sending final output.
""")
```

Inject into your system prompt’s `POLICIES`.

**Practice:**

* Temporarily **weaken** some rules in the schema description.
* Keep SELF_CHECK_POLICY strong.
* See if the model still self-corrects to valid JSON and consistent tone.

> This gets you closer to “policy-governed agents” that self-verify.

---

## Optional Stretch (30–60 min) – Logging & Evaluation Hooks

If you have time:

* Add a `logs/` folder.
* For each script, log:

  * input prompt
  * system policies
  * raw model output
  * parse success/failure
* Even better: create a small `evaluate.py` that:

  * Loads example inputs
  * Calls your deterministic prompts
  * Checks JSON validity, number of items, etc.

This is the bridge to **Promptfoo/Langfuse-style evaluation** later.

---

## How to Turn This Into Backlog Items

You can split this into 3–4 backlog tasks:

1. **Learn Deterministic Prompting – Core Patterns**
2. **Implement Policy-Based Prompting Profiles**
3. **Combine Deterministic + Policy Prompting in a Mini Orchestrator Lab**
4. **(Optional) Add Logging & Evaluation Harness**

If you want, I can next:

* Turn this entire plan into **GitHub issues** (titles, descriptions, AC).
* Or generate **ready-to-run Python files** for one of the sessions.
