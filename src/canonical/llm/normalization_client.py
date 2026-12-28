import json
import re
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_core.messages import SystemMessage, HumanMessage
from src.common.config import settings
from src.common.logger import get_logger

logger = get_logger(__name__)

class NormalizationLLM:
    def __init__(self):
        self.model = ChatNVIDIA(
            model=settings.LLM_MODEL_NAME,
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY,
            max_tokens=1024,
            model_kwargs={"chat_template_kwargs": {"enable_thinking": False}} if "nemotron-3.5" in settings.LLM_MODEL_NAME.lower() else {},
            temperature=0.0
        )

    async def normalize_batch(self, names: list[str]) -> list[str]:
        messages = self._build_prompt(names)

        raw = ""
        try:
            res = await self.model.ainvoke(messages)
            raw = res.content or ""

            logger.info("Normalization response received (%s chars)", len(raw))

            if raw.strip() == "":
                raise ValueError("LLM returned empty normalization response")

            cleaned = self._strip_json_fences(raw)
            data = json.loads(cleaned)

            normalized = data["normalized"]
            if len(normalized) != len(names) or not all(isinstance(x, str) and x.strip() for x in normalized):
                raise ValueError("Unexpected normalization response shape")
            return normalized

        except Exception as e:
            logger.error("Normalization failed (%s)", type(e).__name__)
            # Classify the provider error without writing credentials or response bodies to logs.
            message = str(e).lower()
            for marker, label in [("401", "authentication (401)"), ("403", "permission (403)"), ("404", "model or endpoint not found (404)"), ("429", "rate limit (429)"), ("402", "billing or quota (402)"), ("unauthorized", "unauthorized"), ("invalid api key", "invalid API key"), ("timeout", "timeout"), ("connection", "connection failure"), ("model", "model-related error")]:
                if marker in message:
                    logger.error("Normalization failure category: %s", label)
                    break
            else:
                logger.error("Normalization provider error could not be classified")
            status = getattr(e, "status_code", None)
            if status is not None:
                logger.error("Normalization provider HTTP status: %s", status)
            raise

    def _strip_json_fences(self, text: str) -> str:
        """Remove ```json ... ``` fences if present."""
        match = re.search(r"```(?:json)?(.*?)```", text, re.DOTALL)
        return match.group(1).strip() if match else text.strip()

    def _build_prompt(self, names: list[str]):
        system = SystemMessage(content="""
You normalize dish names into canonical forms.
Rules:
- Remove chef names, emojis, numbers, restaurant branding.
- Reduce to the simplest dish identity.
- Return STRICT JSON only.

Format:
{
  "normalized": ["...", "..."]
}
""")

        human = HumanMessage(content=json.dumps({"names": names}, indent=2))

        return [system, human]