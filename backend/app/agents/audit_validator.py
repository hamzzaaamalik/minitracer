from typing import Any, Dict, List
from .base import Agent


class AuditValidatorAgent(Agent):
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        rca_output = input_data.get("rca_output", {})
        all_artifacts = input_data.get("all_artifacts", [])
        confidence = input_data.get("confidence", 0.0)

        warnings = []

        evidence_summary = rca_output.get("evidence_summary", [])
        artifact_ids = {a["artifact_id"] for a in all_artifacts}

        for evidence in evidence_summary:
            cited_id = evidence.get("artifact_id", "")
            if cited_id and cited_id not in artifact_ids:
                warnings.append(
                    f"RCA cites non-existent artifact: {cited_id}"
                )

        if confidence > 0.8 and len(evidence_summary) < 3:
            warnings.append(
                f"High confidence ({confidence}) with insufficient evidence ({len(evidence_summary)} items)"
            )

        root_cause = rca_output.get("root_cause", "")
        if "artifact:" not in root_cause and "(artifact:" not in root_cause:
            warnings.append(
                "Root cause statement does not cite any artifacts"
            )

        return {
            "warnings": warnings,
            "passed": len(warnings) == 0,
            "validation_summary": f"Found {len(warnings)} validation issues",
        }
