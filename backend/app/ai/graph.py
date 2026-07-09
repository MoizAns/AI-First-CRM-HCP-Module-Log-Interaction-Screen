from typing import TypedDict, Optional, List, Any
from datetime import datetime, timedelta, date
import re

from langgraph.graph import StateGraph, END
from sqlalchemy.orm import Session

from app.ai.llm_service import llm_service
from app.ai.prompts import (
    INTENT_DETECTION_PROMPT,
    EXTRACTION_PROMPT,
    CHAT_RESPONSE_PROMPT,
)
from app.ai import tools as crm_tools


class AgentState(TypedDict, total=False):
    user_input: str
    hcp_id: Optional[str]
    db: Any  # SQLAlchemy Session (excluded from serialization, used internally)

    intent: str
    tool_selected: str

    interaction_data: dict
    summary: str
    sentiment: str
    products: List[str]
    action_items: List[str]
    next_action: str  # follow-up recommendation text

    tool_result: dict
    response: str
    interaction_id: Optional[str]


# ---------------------------------------------------------------------------
# NODE 1: Intent Detection
# ---------------------------------------------------------------------------
def node_intent_detection(state: AgentState) -> AgentState:
    prompt = INTENT_DETECTION_PROMPT.format(user_input=state["user_input"])
    raw = llm_service.invoke(prompt)
    parsed = llm_service.parse_json(raw)
    intent = parsed.get("intent", "LOG_INTERACTION")
    if intent not in {
        "LOG_INTERACTION", "EDIT_INTERACTION", "GET_HCP_PROFILE",
        "FOLLOW_UP_RECOMMENDATION", "ANALYTICS", "GENERAL",
    }:
        intent = "LOG_INTERACTION"
    state["intent"] = intent
    return state


# ---------------------------------------------------------------------------
# NODE 2: Tool Selection (maps intent -> tool name)
# ---------------------------------------------------------------------------
INTENT_TO_TOOL = {
    "LOG_INTERACTION": "log_interaction",
    "EDIT_INTERACTION": "edit_interaction",
    "GET_HCP_PROFILE": "get_hcp_profile",
    "FOLLOW_UP_RECOMMENDATION": "generate_follow_up",
    "ANALYTICS": "interaction_analytics",
    "GENERAL": "log_interaction",  # default: still try to capture as an interaction
}


def node_tool_selection(state: AgentState) -> AgentState:
    state["tool_selected"] = INTENT_TO_TOOL.get(state["intent"], "log_interaction")
    return state


# ---------------------------------------------------------------------------
# NODE 3: Tool Execution
# ---------------------------------------------------------------------------
def _extract_entities(user_input: str) -> dict:
    prompt = EXTRACTION_PROMPT.format(user_input=user_input)
    raw = llm_service.invoke(prompt)
    return llm_service.parse_json(raw)


def _resolve_relative_date(text: Optional[str]) -> Optional[date]:
    """Best-effort conversion of phrases like 'next Friday' into a real date."""
    if not text:
        return None
    text_lower = text.lower()
    weekdays = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    today = datetime.utcnow().date()

    if "tomorrow" in text_lower:
        return today + timedelta(days=1)
    if "next week" in text_lower:
        return today + timedelta(days=7)

    for i, wd in enumerate(weekdays):
        if wd in text_lower:
            days_ahead = (i - today.weekday() + 7) % 7
            days_ahead = days_ahead if days_ahead != 0 else 7
            if "next" in text_lower:
                days_ahead += 7 if days_ahead <= 7 else 0
            return today + timedelta(days=days_ahead)

    match = re.search(r"(\d{4}-\d{2}-\d{2})", text)
    if match:
        try:
            return datetime.strptime(match.group(1), "%Y-%m-%d").date()
        except ValueError:
            pass
    return None


def node_tool_execution(state: AgentState) -> AgentState:
    db: Session = state["db"]
    tool = state["tool_selected"]
    user_input = state["user_input"]

    if tool == "log_interaction":
        extracted = _extract_entities(user_input)
        follow_up = _resolve_relative_date(extracted.get("follow_up_recommendation") or user_input)

        result = crm_tools.tool_log_interaction(
            db=db,
            hcp_name=extracted.get("hcp_name"),
            hcp_id=state.get("hcp_id"),
            interaction_type=extracted.get("interaction_type") or "Visit",
            raw_notes=user_input,
            summary=extracted.get("summary") or user_input,
            sentiment=extracted.get("sentiment") or "Neutral",
            products_discussed=extracted.get("products_discussed") or [],
            follow_up_date=follow_up,
            action_items=extracted.get("action_items") or [],
        )
        state["tool_result"] = result
        state["summary"] = result["summary"]
        state["sentiment"] = result["sentiment"]
        state["products"] = result["products_discussed"]
        state["action_items"] = result["action_items"]
        state["next_action"] = extracted.get("follow_up_recommendation") or "Schedule a follow-up."
        state["interaction_id"] = result["id"]

    elif tool == "edit_interaction":
        # Expect the interaction id to already be known via hcp_id param reuse, else best-effort no-op
        extracted = _extract_entities(user_input)
        state["tool_result"] = {"message": "Please provide the interaction ID to edit via the History page."}
        state["summary"] = extracted.get("summary", "")
        state["sentiment"] = extracted.get("sentiment", "Neutral")
        state["products"] = extracted.get("products_discussed", [])
        state["action_items"] = extracted.get("action_items", [])
        state["next_action"] = extracted.get("follow_up_recommendation", "")

    elif tool == "get_hcp_profile":
        extracted = _extract_entities(user_input)
        profile = crm_tools.tool_get_hcp_profile(db=db, hcp_name=extracted.get("hcp_name"))
        state["tool_result"] = profile or {"message": "HCP not found."}
        state["summary"] = ""
        state["sentiment"] = ""
        state["products"] = []
        state["action_items"] = []
        state["next_action"] = ""

    elif tool == "generate_follow_up":
        extracted = _extract_entities(user_input)
        rec = crm_tools.tool_generate_follow_up(
            llm_invoke_fn=llm_service.invoke,
            summary=extracted.get("summary", user_input),
            sentiment=extracted.get("sentiment", "Neutral"),
            products=extracted.get("products_discussed", []),
        )
        state["tool_result"] = rec
        state["summary"] = extracted.get("summary", "")
        state["sentiment"] = extracted.get("sentiment", "Neutral")
        state["products"] = extracted.get("products_discussed", [])
        state["action_items"] = []
        state["next_action"] = rec.get("follow_up_recommendation", "")

    elif tool == "interaction_analytics":
        analytics = crm_tools.tool_interaction_analytics(db=db)
        state["tool_result"] = analytics
        state["summary"] = ""
        state["sentiment"] = ""
        state["products"] = []
        state["action_items"] = []
        state["next_action"] = ""

    else:
        state["tool_result"] = {}

    return state


# ---------------------------------------------------------------------------
# NODE 4: LLM Response (natural language confirmation to the user)
# ---------------------------------------------------------------------------
def node_llm_response(state: AgentState) -> AgentState:
    tool = state["tool_selected"]

    if tool == "log_interaction":
        prompt = CHAT_RESPONSE_PROMPT.format(
            summary=state.get("summary", ""),
            sentiment=state.get("sentiment", ""),
            products=", ".join(state.get("products", [])) or "None mentioned",
            action_items=", ".join(state.get("action_items", [])) or "None",
            follow_up=state.get("next_action", ""),
        )
        state["response"] = llm_service.invoke(prompt).strip()

    elif tool == "get_hcp_profile":
        result = state["tool_result"]
        if "message" in result:
            state["response"] = result["message"]
        else:
            state["response"] = (
                f"Dr. {result['name']} ({result.get('specialization') or 'N/A'}) at "
                f"{result.get('hospital') or 'N/A'}, {result.get('city') or 'N/A'}. "
                f"Total interactions on file: {result['total_interactions']}."
            )

    elif tool == "generate_follow_up":
        state["response"] = state["tool_result"].get(
            "follow_up_recommendation", "I recommend scheduling a follow-up soon."
        )

    elif tool == "interaction_analytics":
        r = state["tool_result"]
        top_products = ", ".join([p["product"] for p in r.get("most_discussed_products", [])]) or "N/A"
        state["response"] = (
            f"You have logged {r['total_interactions']} interactions across {r['total_hcps']} HCPs. "
            f"Sentiment: {r['positive_sentiment_count']} positive, {r['neutral_sentiment_count']} neutral, "
            f"{r['negative_sentiment_count']} negative. Upcoming follow-ups: {r['upcoming_follow_ups']}. "
            f"Most discussed products: {top_products}."
        )

    elif tool == "edit_interaction":
        state["response"] = state["tool_result"].get(
            "message", "Interaction updated."
        )

    else:
        state["response"] = "I've processed your request."

    return state


# ---------------------------------------------------------------------------
# Build the graph
# ---------------------------------------------------------------------------
def build_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("intent_detection", node_intent_detection)
    workflow.add_node("tool_selection", node_tool_selection)
    workflow.add_node("tool_execution", node_tool_execution)
    workflow.add_node("llm_response", node_llm_response)

    workflow.set_entry_point("intent_detection")
    workflow.add_edge("intent_detection", "tool_selection")
    workflow.add_edge("tool_selection", "tool_execution")
    workflow.add_edge("tool_execution", "llm_response")
    workflow.add_edge("llm_response", END)

    return workflow.compile()


_compiled_graph = None


def get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def run_agent(db: Session, user_input: str, hcp_id: Optional[str] = None) -> AgentState:
    graph = get_graph()
    initial_state: AgentState = {
        "user_input": user_input,
        "hcp_id": hcp_id,
        "db": db,
    }
    final_state = graph.invoke(initial_state)
    return final_state
