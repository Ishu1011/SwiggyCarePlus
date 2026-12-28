import json
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_core.messages import HumanMessage, SystemMessage
from src.common.config import settings
from src.common.logger import get_logger

logger = get_logger(__name__)

class LLMClient:
    def __init__(self):
        self.model = ChatNVIDIA(
            model=settings.LLM_MODEL_NAME,
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY,
            max_tokens=4096,
            model_kwargs={"chat_template_kwargs": {"enable_thinking": False}} if "nemotron-3.5" in settings.LLM_MODEL_NAME.lower() else {},
        )

    async def extract_multiple(self, dishes: list[dict]) -> list[dict]:
        prompt = self._build_batch_prompt(dishes)

        logger.info("Calling NVIDIA LLM for batch ingredient extraction")

        raw = ""

        try:
            response = await self.model.ainvoke(prompt)

            logger.info("Ingredient model response received")

            raw = response.content if hasattr(response, "content") else None

            logger.info("Ingredient response length: %s", len(raw or ""))

            if not raw or raw.strip() == "":
                raise ValueError("LLM returned empty response")

            raw = raw.strip()
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
            data = json.loads(raw)
            return data["results"]

        except Exception as e:
            logger.error("Ingredient extraction failed (%s)", type(e).__name__)
            raise ValueError("Ingredient model returned invalid or unavailable JSON") from e


   
    def _build_batch_prompt(self, dishes: list[dict]) -> list:
        system_msg = SystemMessage(content="""
            You are a culinary intelligence model capable of inferring realistic ingredients used to cook dishes across global cuisines.

            Your responsibilities:
            1. Think deeply and logically about what ingredients are required to prepare each dish.
            2. Consider:
            - Base ingredients
            - Spices
            - Marinades
            - Garnishes
            - Oils & fats
            - Sauces & bases
            - Region-specific variations
            3. Estimate probability (0.0–1.0) based on how likely each ingredient is used.
            4. Return STRICT JSON. No explanation or comments inside the JSON.make sure the JSON is valid.brackets, commas, quotes, everything are correct.

            JSON Format:
            {
            "results": [
                {
                "dish_id": ...,
                "dish_name": "...",
                "ingredients": [
                    {"ingredient": "ingredient_name", "probability": 0.xx},
                    ...
                ]
                },
                ...
            ]
            }
            """)
        
        few_shot_examples = HumanMessage(content=f"""
            ### FEW-SHOT EXAMPLE 1 - Italian: Margherita Pizza
            Input:
            [
            {{
                "dish_id": 2,
                "dish_name": "Margherita Pizza",
                "description": "Classic Italian pizza with tomato sauce, cheese, and basil."
            }}
            ]

            Output:
            {{
            "results": [
                {{
                "dish_id": 2,
                "dish_name": "Margherita Pizza",
                "ingredients": [
                    {{"ingredient": "pizza dough", "probability": 0.99}},
                    {{"ingredient": "tomato sauce", "probability": 0.97}},
                    {{"ingredient": "mozzarella cheese", "probability": 0.95}},
                    {{"ingredient": "basil", "probability": 0.92}},
                    {{"ingredient": "olive oil", "probability": 0.88}},
                    {{"ingredient": "salt", "probability": 0.90}}
                ]
                }}
            ]
            }}

            ### FEW-SHOT EXAMPLE 2 — Chinese: Veg Fried Rice
            Input:
            [
            {{
                "dish_id": 4,
                "dish_name": "Veg Fried Rice",
                "description": "Stir-fried rice with vegetables, soy sauce, and seasoning."
            }}
            ]

            Output:
            {{
            "results": [
                {{
                "dish_id": 4,
                "dish_name": "Veg Fried Rice",
                "ingredients": [
                    {{"ingredient": "rice", "probability": 0.99}},
                    {{"ingredient": "carrot", "probability": 0.93}},
                    {{"ingredient": "capsicum", "probability": 0.90}},
                    {{"ingredient": "spring onion", "probability": 0.88}},
                    {{"ingredient": "soy sauce", "probability": 0.85}},
                    {{"ingredient": "garlic", "probability": 0.82}},
                    {{"ingredient": "oil", "probability": 0.87}},
                    {{"ingredient": "pepper", "probability": 0.79}},
                    {{"ingredient": "salt", "probability": 0.98}}
                ]
                }}
            ]
            }}

            ### NOW YOUR TURN — PROCESS THESE DISHES:
            {json.dumps(dishes, indent=2)}

            Return STRICT JSON with the schema described earlier.
            """)

        return [system_msg, few_shot_examples]
    
    async def _llm_testing_call(self, prompt: str) -> str:
        """Synchronous call for testing purposes only."""
        print(">>>>>>>>>>>>>testing llm call<<<<<<<<<<<<<")
        response = await self.model.ainvoke("your are culinary expert. Liat all possible ingredients in " + str(prompt))
        print(response.content)
