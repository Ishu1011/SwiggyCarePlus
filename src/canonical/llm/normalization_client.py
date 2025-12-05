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
            temperature=0.0
        )

    async def normalize_batch(self, names: list[str]) -> list[str]:
        messages = self._build_prompt(names)

        raw = ""
        try:
            res = await self.model.ainvoke(messages)
            raw = res.content or ""

            logger.error("NORMALIZATION RAW:\n%s", raw)

            if raw.strip() == "":
                raise ValueError("LLM returned empty normalization response")

            cleaned = self._strip_json_fences(raw)
            data = json.loads(cleaned)

            return data["normalized"]

        except Exception as e:
            logger.error("Normalization JSON parsing failed.\nRaw:\n%s", raw)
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