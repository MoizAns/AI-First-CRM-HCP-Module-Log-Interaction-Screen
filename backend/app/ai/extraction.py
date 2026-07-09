import json
from datetime import date
from app.ai.llm_service import llm_service


EXTRACTION_PROMPT = """
You are a CRM interaction extraction engine.

Convert the user note into VALID JSON ONLY.

Return exactly:

{
  "hcp_name": null,
  "interaction_type": null,
  "date": null,
  "time": null,
  "attendees": [],
  "topics_discussed": null,
  "materials_shared": [],
  "sentiment": null,
  "products_discussed": [],
  "follow_up_date": null,
  "action_items": [],
  "summary": null
}

Rules:

- Return ONLY JSON.
- No markdown.
- No explanation.
- Infer sentiment when possible.
- Use YYYY-MM-DD dates.
- Use HH:MM format.
"""

def extract_interaction(message: str):
    prompt = f"""
{EXTRACTION_PROMPT}

User Note:

{message}
"""

    raw = llm_service.invoke(prompt)

    raw = raw.strip()

    if raw.startswith("```"):
        raw = raw.replace("```json", "")
        raw = raw.replace("```", "")
        raw = raw.strip()

    return json.loads(raw)