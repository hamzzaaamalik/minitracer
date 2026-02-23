from app.core.state import InvestigationState
from app.models import Artifact, ArtifactType


async def validate_audit(
    state: InvestigationState, agents, artifact_store, **kwargs
) -> InvestigationState:
    rca_artifacts = [a for a in state["artifacts"]]

    evidence_list = state.get("evidence", [])
    confidence = state.get("confidence", 0.0)
    root_cause = state.get("root_cause", "")

    input_data = {
        "rca_output": {
            "root_cause": root_cause,
            "evidence_summary": evidence_list,
        },
        "all_artifacts": [{"artifact_id": aid} for aid in state["artifacts"]],
        "confidence": confidence,
    }

    result = await agents["audit_validator"].execute(input_data)

    artifact = Artifact(
        investigation_id=state["investigation_id"],
        type=ArtifactType.AUDIT_REPORT,
        node_name="validate_audit",
        payload=result,
    )
    await artifact_store.create(artifact)

    state["warnings"] = result.get("warnings", [])
    state["artifacts"].append(artifact.artifact_id)
    return state
