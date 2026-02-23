from typing import Any, Dict, List
from datetime import timedelta
from .base import Agent


class HypothesisRankerAgent(Agent):
    def __init__(self, enable_llm: bool = False, llm_client=None):
        self.enable_llm = enable_llm
        self.llm_client = llm_client

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        hypotheses = input_data.get("hypotheses", [])
        correlations = input_data.get("correlations", {})
        alert = input_data.get("alert", {})

        ranked = []
        for idx, hyp in enumerate(hypotheses):
            hyp_id = f"hyp-{idx}"
            rule_score = self._calculate_rule_score(hyp, correlations, alert)

            ranked.append({
                "hypothesis_id": hyp_id,
                "title": hyp["title"],
                "reasoning": hyp["reasoning"],
                "predicted_evidence": hyp["predicted_evidence"],
                "priority_guess": hyp["priority_guess"],
                "rule_score": rule_score,
                "llm_score": 0.0,
                "final_score": rule_score,
                "score_breakdown": {
                    "recent_deploy": correlations.get("has_recent_deploy", False),
                    "dependency_error": correlations.get("has_dependency_error", False),
                    "error_signature_change": correlations.get("error_signature_changed", False),
                },
            })

        ranked.sort(key=lambda x: x["final_score"], reverse=True)

        return {"ranked_hypotheses": ranked}

    def _calculate_rule_score(
        self, hypothesis: Dict, correlations: Dict, alert: Dict
    ) -> float:
        score = 0.0

        if correlations.get("has_recent_deploy", False):
            if "deploy" in hypothesis["title"].lower():
                score += 0.3

        if correlations.get("has_dependency_error", False):
            if "dependency" in hypothesis["title"].lower() or "service" in hypothesis["title"].lower():
                score += 0.2

        if correlations.get("error_signature_changed", False):
            if "error" in hypothesis["title"].lower():
                score += 0.2

        if hypothesis["priority_guess"] == "high":
            score += 0.2
        elif hypothesis["priority_guess"] == "medium":
            score += 0.1

        return min(score, 1.0)
