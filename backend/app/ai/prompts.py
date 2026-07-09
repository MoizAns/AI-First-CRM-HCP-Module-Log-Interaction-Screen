"""
Prompt templates used by the LangGraph agent for the AI-First CRM.
All extraction prompts instruct the model to return STRICT JSON so that
downstream nodes can parse the response deterministically.
"""

INTENT_DETECTION_PROMPT = """You are an intent classification engine for a pharmaceutical CRM assistant.
Classify the user's message into exactly ONE of the following intents:

- LOG_INTERACTION: user is describing a visit/call/meeting with a doctor (HCP) that should be recorded.
- EDIT_INTERACTION: user wants to modify/update a previously logged interaction.
- GET_HCP_PROFILE: user is asking for information about a specific doctor/HCP.
- FOLLOW_UP_RECOMMENDATION: user is asking what the next best action / follow-up should be.
- ANALYTICS: user is asking for stats, counts, or metrics about interactions.
- GENERAL: anything else / small talk / unclear.

Respond with STRICT JSON only, no markdown, no extra text:
{{"intent": "<ONE_OF_THE_ABOVE>"}}

User message: "{user_input}"
"""

EXTRACTION_PROMPT = """You are an AI assistant embedded in a pharmaceutical CRM.
A field representative just typed a free-text note about a visit to a Healthcare Professional (HCP).

Extract structured information from the note below and return STRICT JSON only
(no markdown fences, no commentary) with EXACTLY this shape:

{{
  "hcp_name": "<doctor's name if mentioned, else null>",
  "summary": "<concise 1-2 sentence professional summary of the interaction>",
  "sentiment": "<Positive | Neutral | Negative>",
  "products_discussed": ["<product1>", "<product2>"],
  "action_items": ["<action item 1>", "<action item 2>"],
  "follow_up_recommendation": "<one sentence recommended next step, include a relative or explicit date if mentioned>",
  "interaction_type": "<Visit | Call | Meeting | Conference>"
}}

Rules:
- If a field cannot be determined, use an empty list [] for lists, or null for strings.
- sentiment must reflect the HCP's attitude toward the product/discussion, not the rep's tone.
- Keep the summary factual and concise, suitable for a CRM record.
- products_discussed should only include actual drug/product names mentioned.

Field rep note: "{user_input}"
"""

FOLLOW_UP_PROMPT = """You are a pharmaceutical sales strategy assistant.
Given the interaction summary and sentiment below, suggest the single best next follow-up action
for the field representative. Be specific and actionable (1-2 sentences).

Interaction summary: {summary}
Sentiment: {sentiment}
Products discussed: {products}

Respond with STRICT JSON only:
{{"follow_up_recommendation": "<your recommendation>"}}
"""

CHAT_RESPONSE_PROMPT = """You are a helpful, concise AI assistant inside a pharmaceutical CRM chat logger.
The field representative just logged the following interaction via chat, and it has been saved successfully.

Interaction summary: {summary}
Sentiment: {sentiment}
Products discussed: {products}
Action items: {action_items}
Follow-up recommendation: {follow_up}

Write a short, friendly confirmation message (2-4 sentences) to the field representative confirming
what was logged and highlighting the recommended follow-up. Do not repeat raw JSON, write natural language.
"""
