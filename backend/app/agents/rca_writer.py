from typing import Any, Dict
from app.llm.client import LLMClient
from app.llm.prompts import PROMPTS
from app.llm.schemas import LLM_SCHEMAS
from .base import Agent


class RCAWriterAgent(Agent):
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        investigation_summary = input_data.get("investigation_summary", "")
        evidence_list = input_data.get("evidence_list", "")
        hypotheses_verdicts = input_data.get("hypotheses_verdicts", "")

        variables = {
            "investigation_summary": investigation_summary,
            "evidence_list": evidence_list,
            "hypotheses_verdicts": hypotheses_verdicts,
        }

        result = await self.llm_client.generate_with_schema(
            agent_type="rca_writer",
            variables=variables,
            prompt_templates=PROMPTS,
            schema=LLM_SCHEMAS["rca_writer"],
        )

        return result
