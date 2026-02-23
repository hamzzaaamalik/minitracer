from datetime import datetime
from typing import Any, Dict
from uuid import uuid4
from app.core.state import InvestigationState
from app.models import Artifact, ArtifactType, NormalizedAlert, TimeWindow


async def normalize_alert(
    state: InvestigationState, artifact_store, **kwargs
) -> InvestigationState:
    raw_alert = state["raw_alert"]

    alert_type = raw_alert.get("alert_type")
    if not alert_type:
        title = raw_alert.get("title", "").lower()
        if "5xx" in title or "error rate" in title:
            alert_type = "error_rate_spike"
        elif "pipeline" in title or "etl" in title:
            alert_type = "pipeline_failure"
        elif "latency" in title or "p95" in title:
            alert_type = "latency_spike"
        else:
            alert_type = "error_rate_spike"

    normalized = NormalizedAlert(
        alert_id=raw_alert.get("alert_id", f"alert-{uuid4().hex[:8]}"),
        alert_type=alert_type,
        title=raw_alert.get("title", "Unknown Alert"),
        service=raw_alert.get("service", "unknown"),
        environment=raw_alert.get("environment", "prod"),
        severity=raw_alert.get("severity", "sev2"),
        timestamp=datetime.fromisoformat(raw_alert["timestamp"]) if "timestamp" in raw_alert else datetime.utcnow(),
        window=TimeWindow(
            start=datetime.fromisoformat(raw_alert["window"]["start"]),
            end=datetime.fromisoformat(raw_alert["window"]["end"]),
        ),
        tags=raw_alert.get("tags", {}),
        raw=raw_alert,
    )

    artifact = Artifact(
        investigation_id=state["investigation_id"],
        type=ArtifactType.NORMALIZED_ALERT,
        node_name="normalize_alert",
        payload=normalized.model_dump(mode="json"),
    )
    await artifact_store.create(artifact)

    state["normalized_alert"] = normalized.model_dump(mode="json")
    state["artifacts"].append(artifact.artifact_id)
    return state
