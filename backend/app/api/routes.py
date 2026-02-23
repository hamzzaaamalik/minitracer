from fastapi import APIRouter, HTTPException
from app.api.schemas import InvestigateRequest, InvestigateResponse
from app.core.investigation import InvestigationOrchestrator
from app.storage import SQLiteArtifactStore, SQLiteInvestigationStore
from app.config import settings

router = APIRouter()
orchestrator = InvestigationOrchestrator()


@router.post("/investigate", response_model=InvestigateResponse)
async def investigate_alert(request: InvestigateRequest):
    try:
        result = await orchestrator.investigate(request.alert, request.config)
        return InvestigateResponse(
            investigation_id=result.investigation_id,
            status=result.status,
            root_cause=result.root_cause,
            confidence=result.confidence,
            evidence=result.evidence,
            recommended_fixes=result.recommended_fixes,
            hypotheses=result.hypotheses,
            report_markdown=result.report_markdown,
            trace=result.trace,
            artifacts=result.artifacts,
            warnings=result.warnings,
            duration_ms=result.duration_ms or 0,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/investigations/{investigation_id}")
async def get_investigation(investigation_id: str):
    store = SQLiteInvestigationStore(settings.db_path)
    result = await store.get(investigation_id)
    if not result:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return result


@router.get("/investigations/{investigation_id}/artifacts")
async def get_investigation_artifacts(investigation_id: str):
    store = SQLiteArtifactStore(settings.db_path)
    artifacts = await store.list_by_investigation(investigation_id)
    return {"artifacts": artifacts}


@router.get("/artifacts/{artifact_id}")
async def get_artifact(artifact_id: str):
    store = SQLiteArtifactStore(settings.db_path)
    artifact = await store.get(artifact_id)
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
    return artifact


@router.get("/investigations")
async def list_investigations(limit: int = 20):
    store = SQLiteInvestigationStore(settings.db_path)
    investigations = await store.list_recent(limit)
    return {"investigations": investigations}
