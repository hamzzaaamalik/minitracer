from app.core.state import InvestigationState
from app.models import Artifact, ArtifactType


async def rank_hypotheses(
    state: InvestigationState, agents, artifact_store, **kwargs
) -> InvestigationState:
    hypotheses = state["hypotheses"]
    correlations = state["correlations"]
    alert = state["normalized_alert"]

    input_data = {
        "hypotheses": hypotheses,
        "correlations": correlations,
        "alert": alert,
    }

    result = await agents["hypothesis_ranker"].execute(input_data)
    ranked = result.get("ranked_hypotheses", [])

    artifact = Artifact(
        investigation_id=state["investigation_id"],
        type=ArtifactType.HYPOTHESIS_RANKINGS,
        node_name="rank_hypotheses",
        payload={"ranked_hypotheses": ranked},
    )
    await artifact_store.create(artifact)

    state["ranked_hypotheses"] = ranked
    state["artifacts"].append(artifact.artifact_id)
    return state
