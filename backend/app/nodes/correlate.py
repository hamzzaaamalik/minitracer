from datetime import datetime, timedelta
from app.core.state import InvestigationState
from app.models import Artifact, ArtifactType


async def correlate_signals(
    state: InvestigationState, artifact_store, **kwargs
) -> InvestigationState:
    alert = state["normalized_alert"]
    context = state["context"]

    timestamp_val = alert["timestamp"]
    alert_time = datetime.fromisoformat(timestamp_val) if isinstance(timestamp_val, str) else timestamp_val
    recent_deploys = context.get("recent_deploys", [])

    has_recent_deploy = False
    deploy_correlation = []

    for deploy in recent_deploys:
        deploy_time = datetime.fromisoformat(deploy["timestamp"])
        time_diff = (alert_time - deploy_time).total_seconds() / 60

        if 0 <= time_diff <= 30:
            has_recent_deploy = True
            deploy_correlation.append({
                "version": deploy["version"],
                "minutes_before_alert": time_diff,
                "correlation_score": 0.9,
            })

    has_dependency_error = len(context.get("dependencies", {}).get("depends_on", [])) > 0
    error_signature_changed = False

    correlations = {
        "has_recent_deploy": has_recent_deploy,
        "deploy_correlation": deploy_correlation,
        "has_dependency_error": has_dependency_error,
        "error_signature_changed": error_signature_changed,
        "temporal_correlation_score": 0.8 if has_recent_deploy else 0.2,
    }

    artifact = Artifact(
        investigation_id=state["investigation_id"],
        type=ArtifactType.CORRELATION_REPORT,
        node_name="correlate_signals",
        payload=correlations,
    )
    await artifact_store.create(artifact)

    state["correlations"] = correlations
    state["artifacts"].append(artifact.artifact_id)
    return state
