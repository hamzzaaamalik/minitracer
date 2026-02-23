from app.core.state import InvestigationState
from app.models import Artifact, ArtifactType


async def write_rca(
    state: InvestigationState, agents, artifact_store, **kwargs
) -> InvestigationState:
    investigation_results = state["investigation_results"]

    investigation_summary = "\n".join([
        f"Hypothesis: {r['title']}\nVerdict: {r['verdict']}\nConfidence: {r['confidence']}\nEvidence: {len(r.get('evidence', []))} items"
        for r in investigation_results
    ])

    evidence_list = "\n".join([
        f"Artifact {r['artifact_id']}: {r['reasoning']}"
        for r in investigation_results
    ])

    hypotheses_verdicts = "\n".join([
        f"- {r['title']}: {r['verdict']} (confidence: {r['confidence']})"
        for r in investigation_results
    ])

    input_data = {
        "investigation_summary": investigation_summary,
        "evidence_list": evidence_list,
        "hypotheses_verdicts": hypotheses_verdicts,
    }

    result = await agents["rca_writer"].execute(input_data)

    artifact = Artifact(
        investigation_id=state["investigation_id"],
        type=ArtifactType.FINAL_RCA,
        node_name="write_rca",
        payload=result,
    )
    await artifact_store.create(artifact)

    state["root_cause"] = result.get("root_cause", "Unknown")
    state["confidence"] = result.get("confidence", 0.0)
    state["recommended_fixes"] = result.get("recommended_fixes", [])
    state["report_markdown"] = result.get("root_cause", "")
    state["evidence"] = [
        {
            "artifact_id": e["artifact_id"],
            "type": "evidence",
            "summary": e["finding"],
            "relevance": e.get("relevance"),
        }
        for e in result.get("evidence_summary", [])
    ]
    state["artifacts"].append(artifact.artifact_id)
    return state
