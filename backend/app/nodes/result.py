from datetime import datetime
from app.core.state import InvestigationState


async def return_result(state: InvestigationState, **kwargs) -> InvestigationState:
    start_time = state["start_time"]
    duration_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)

    state["status"] = "completed"

    hypotheses_verdicts = []
    for result in state.get("investigation_results", []):
        hypotheses_verdicts.append({
            "hypothesis_id": result.get("hypothesis_id", "unknown"),
            "title": result.get("title", "Unknown"),
            "verdict": result.get("verdict", "inconclusive"),
            "confidence": result.get("confidence", 0.0),
            "reasoning": result.get("reasoning", ""),
            "evidence_artifact_ids": [result.get("artifact_id", "")],
            "score": result.get("confidence", 0.0),
        })

    state["investigation_results"] = hypotheses_verdicts

    return state
