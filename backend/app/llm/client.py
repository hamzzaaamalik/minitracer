import json
import logging
from typing import Any, Dict, Optional

from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.temperature = settings.openai_temperature

        if not self.api_key:
            logger.warning("OpenAI API key not configured - LLM features will fail")
            self.client = None
        else:
            self.client = AsyncOpenAI(api_key=self.api_key)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not self.client:
            raise ValueError("OpenAI API key not configured")

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            if response_format:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    response_format={"type": "json_object"},
                )
            else:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                )

            content = response.choices[0].message.content

            if response_format:
                try:
                    return json.loads(content)
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse JSON from LLM: {e}")
                    logger.error(f"Raw content: {content}")

                    retry_prompt = f"{user_prompt}\n\nYour previous response was invalid JSON. Please output only valid JSON."
                    retry_response = await self.client.chat.completions.create(
                        model=self.model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": retry_prompt},
                        ],
                        temperature=self.temperature,
                        response_format={"type": "json_object"},
                    )
                    return json.loads(retry_response.choices[0].message.content)

            return {"response": content}

        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise

    async def generate_with_schema(
        self, agent_type: str, variables: Dict[str, str], prompt_templates: Dict, schema: Dict
    ) -> Dict[str, Any]:
        system_prompt = prompt_templates[agent_type]["system"]
        user_template = prompt_templates[agent_type]["user"]
        user_prompt = user_template.format(**variables)

        return await self.generate(system_prompt, user_prompt, response_format=schema)
