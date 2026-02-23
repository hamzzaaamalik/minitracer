from app.core.state import InvestigationState
from app.models import Artifact, ArtifactType


async def generate_hypotheses(
    state: InvestigationState, agents, artifact_store, **kwargs
) -> InvestigationState:
    problem_frame = state["problem_frame"]
    context = state["context"]
    correlations = state["correlations"]

    deploys_summary = "\n".join(
        [f"- {d['version']} at {d['timestamp']}" for d in context.get("recent_deploys", [])]
    ) or "None"

    dependencies_summary = f"Depends on: {', '.join(context.get('dependencies', {}).get('depends_on', []))}"

    correlations_summary = f"Recent deploy: {correlations.get('has_recent_deploy', False)}"

    input_data = {
        "alert_summary": problem_frame,
        "deploys_summary": deploys_summary,
        "dependencies_summary": dependencies_summary,
        "correlations_summary": correlations_summary,
        "historical_summary": "No historical data available",
    }

    result = await agents["hypothesis_generator"].execute(input_data)
    hypotheses = result.get("hypotheses", [])

    artifact = Artifact(
        investigation_id=state["investigation_id"],
        type=ArtifactType.HYPOTHESIS_LIST,
        node_name="generate_hypotheses",
        payload={"hypotheses": hypotheses},
    )
    await artifact_store.create(artifact)

    state["hypotheses"] = hypotheses
    state["artifacts"].append(artifact.artifact_id)
    return state
