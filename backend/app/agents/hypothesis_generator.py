from typing import Any, Dict
from app.llm.client import LLMClient
from app.llm.prompts import PROMPTS
from app.llm.schemas import LLM_SCHEMAS
from .base import Agent


class HypothesisGeneratorAgent(Agent):
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        alert_summary = input_data.get("alert_summary", "")
        deploys_summary = input_data.get("deploys_summary", "None")
        dependencies_summary = input_data.get("dependencies_summary", "None")
        correlations_summary = input_data.get("correlations_summary", "None")
        historical_summary = input_data.get("historical_summary", "None")

        variables = {
            "alert_summary": alert_summary,
            "deploys_summary": deploys_summary,
            "dependencies_summary": dependencies_summary,
            "correlations_summary": correlations_summary,
            "historical_summary": historical_summary,
        }

        result = await self.llm_client.generate_with_schema(
            agent_type="hypothesis_generator",
            variables=variables,
            prompt_templates=PROMPTS,
            schema=LLM_SCHEMAS["hypothesis_generator"],
        )

        return result
