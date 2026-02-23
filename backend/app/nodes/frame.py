from app.core.state import InvestigationState
from app.models import Artifact, ArtifactType


async def frame_problem(
    state: InvestigationState, artifact_store, **kwargs
) -> InvestigationState:
    alert = state["normalized_alert"]
    context = state["context"]
    correlations = state["correlations"]

    service = alert["service"]
    alert_type = alert["alert_type"]
    severity = alert["severity"]

    recent_deploys = context.get("recent_deploys", [])
    deploy_info = (
        f"Recent deploy: {recent_deploys[0]['version']}" if recent_deploys else "No recent deploys"
    )

    correlation_info = ""
    if correlations.get("has_recent_deploy"):
        correlation_info = f"Deploy occurred {correlations['deploy_correlation'][0]['minutes_before_alert']:.0f} minutes before alert"

    problem_frame = f"""Service: {service}
Alert Type: {alert_type}
Severity: {severity}
{deploy_info}
{correlation_info}

Summary: {alert['title']}"""

    artifact = Artifact(
        investigation_id=state["investigation_id"],
        type=ArtifactType.PROBLEM_FRAME,
        node_name="frame_problem",
        payload={"problem_frame": problem_frame},
    )
    await artifact_store.create(artifact)

    state["problem_frame"] = problem_frame
    state["artifacts"].append(artifact.artifact_id)
    return state
