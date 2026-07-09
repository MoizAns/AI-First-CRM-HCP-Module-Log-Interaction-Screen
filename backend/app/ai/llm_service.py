import json
import re
import logging

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from app.config import get_settings

logger = logging.getLogger("llm_service")
settings = get_settings()


class LLMService:
    """
    Reusable wrapper around ChatGroq that:
      - uses gemma2-9b-it as the primary model
      - falls back to llama-3.3-70b-versatile if the primary call fails
      - provides a helper to reliably parse JSON out of model responses
    """

    def __init__(self):
        self._primary = None
        self._fallback = None

    def _get_primary(self) -> ChatGroq:
        if self._primary is None:
            self._primary = ChatGroq(
                api_key=settings.GROQ_API_KEY,
                model=settings.GROQ_PRIMARY_MODEL,
                temperature=0.2,
            )
        return self._primary

    def _get_fallback(self) -> ChatGroq:
        if self._fallback is None:
            self._fallback = ChatGroq(
                api_key=settings.GROQ_API_KEY,
                model=settings.GROQ_FALLBACK_MODEL,
                temperature=0.2,
            )
        return self._fallback

    def invoke(self, prompt: str) -> str:
        """Send a prompt to the primary model, falling back on failure."""
        try:
            result = self._get_primary().invoke([HumanMessage(content=prompt)])
            return result.content
        except Exception as e:
            logger.warning(f"Primary model failed ({settings.GROQ_PRIMARY_MODEL}): {e}. "
                            f"Falling back to {settings.GROQ_FALLBACK_MODEL}.")
            result = self._get_fallback().invoke([HumanMessage(content=prompt)])
            return result.content

    @staticmethod
    def parse_json(raw_text: str) -> dict:
        """Extract and parse the first JSON object found in a model response."""
        if not raw_text:
            return {}
        text = raw_text.strip()
        text = re.sub(r"^```(json)?", "", text.strip(), flags=re.IGNORECASE).strip()
        text = re.sub(r"```$", "", text.strip()).strip()
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            return {}
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse JSON from LLM output: {text[:300]}")
            return {}


llm_service = LLMService()
