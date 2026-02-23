from app.core.state import InvestigationState
from app.models import Artifact, ArtifactType


async def investigate(
    state: InvestigationState, agents, artifact_store, connectors, **kwargs
) -> InvestigationState:
    ranked_hypotheses = state["ranked_hypotheses"]
    alert = state["normalized_alert"]
    top_k = state["inv_config"].get("top_k_hypotheses", 3)

    investigation_results = []

    for hypothesis in ranked_hypotheses[:top_k]:
        input_data = {
            "hypothesis": hypothesis,
            "alert": alert,
        }

        agents["investigator"].connectors = connectors
        result = await agents["investigator"].execute(input_data)

        artifact = Artifact(
            investigation_id=state["investigation_id"],
            type=ArtifactType.INVESTIGATION_RESULT,
            node_name="investigate",
            payload=result,
            metadata={"hypothesis_id": hypothesis.get("hypothesis_id")},
        )
        await artifact_store.create(artifact)

        state["artifacts"].append(artifact.artifact_id)
        investigation_results.append({
            **result,
            "title": hypothesis.get("title"),
            "artifact_id": artifact.artifact_id,
        })

    state["investigation_results"] = investigation_results
    return state
