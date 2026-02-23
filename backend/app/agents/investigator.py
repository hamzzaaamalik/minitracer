from typing import Any, Dict, List
from datetime import datetime
from .base import Agent


class InvestigatorAgent(Agent):
    def __init__(self, connectors: Dict):
        self.connectors = connectors

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        hypothesis = input_data.get("hypothesis", {})
        alert = input_data.get("alert", {})
        window = alert.get("window", {})

        start = datetime.fromisoformat(window["start"])
        end = datetime.fromisoformat(window["end"])
        service = alert.get("service", "")

        evidence = []
        verdict = "inconclusive"
        confidence = 0.0

        predicted_evidence = hypothesis.get("predicted_evidence", [])

        for prediction in predicted_evidence:
            if "log" in prediction.lower():
                logs = await self.connectors["logs"].get_logs(
                    service=service, start=start, end=end, limit=20
                )
                if logs:
                    error_logs = [l for l in logs if l.level in ["ERROR", "FATAL"]]
                    if error_logs:
                        evidence.append({
                            "type": "logs",
                            "count": len(error_logs),
                            "sample": error_logs[0].message if error_logs else None,
                        })
                        confidence += 0.3

            if "metric" in prediction.lower() or "latency" in prediction.lower():
                metrics = await self.connectors["metrics"].get_metrics(
                    query=f"{service}.error_rate", start=start, end=end
                )
                if metrics.data_points:
                    high_values = [p for p in metrics.data_points if p.value > 0.1]
                    if high_values:
                        evidence.append({
                            "type": "metrics",
                            "metric": metrics.metric_name,
                            "max_value": max(p.value for p in high_values),
                        })
                        confidence += 0.3

            if "deploy" in prediction.lower():
                deploys = await self.connectors["deploys"].get_deploys(
                    service=service, since=start, environment=alert.get("environment", "prod")
                )
                if deploys:
                    evidence.append({
                        "type": "deploys",
                        "count": len(deploys),
                        "latest": deploys[0].version if deploys else None,
                    })
                    confidence += 0.4

        if confidence >= 0.6:
            verdict = "supported"
        elif confidence >= 0.3:
            verdict = "inconclusive"
        else:
            verdict = "rejected"

        return {
            "hypothesis_id": hypothesis.get("hypothesis_id", "unknown"),
            "verdict": verdict,
            "confidence": min(confidence, 1.0),
            "evidence": evidence,
            "reasoning": f"Found {len(evidence)} pieces of evidence supporting this hypothesis",
        }
