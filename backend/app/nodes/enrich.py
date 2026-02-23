from datetime import datetime, timedelta
from app.core.state import InvestigationState
from app.models import Artifact, ArtifactType


async def enrich_context(
    state: InvestigationState, connectors, artifact_store, **kwargs
) -> InvestigationState:
    alert = state["normalized_alert"]
    service = alert["service"]
    timestamp_str = alert["timestamp"]
    timestamp = datetime.fromisoformat(timestamp_str) if isinstance(timestamp_str, str) else timestamp_str
    environment = alert["environment"]

    lookback = timestamp - timedelta(hours=24)

    deploys = await connectors["deploys"].get_deploys(
        service=service, since=lookback, environment=environment
    )
    dependencies = await connectors["dependencies"].get_dependencies(service=service)
    changes = await connectors["changes"].get_changes(service=service, since=lookback)

    context = {
        "recent_deploys": [
            {
                "version": d.version,
                "timestamp": d.timestamp.isoformat(),
                "status": d.status,
            }
            for d in deploys
        ],
        "dependencies": {
            "service": dependencies.service,
            "depends_on": dependencies.depends_on,
            "type": dependencies.dependency_type,
        },
        "recent_changes": [
            {
                "type": c.change_type,
                "description": c.description,
                "timestamp": c.timestamp.isoformat(),
            }
            for c in changes
        ],
    }

    artifact = Artifact(
        investigation_id=state["investigation_id"],
        type=ArtifactType.CONTEXT_ENRICHMENT,
        node_name="enrich_context",
        payload=context,
    )
    await artifact_store.create(artifact)

    state["context"] = context
    state["artifacts"].append(artifact.artifact_id)
    return state
