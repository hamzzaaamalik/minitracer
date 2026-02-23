from typing import Any, Dict, Optional
from pydantic import BaseModel


class InvestigateRequest(BaseModel):
    alert: Dict[str, Any]
    config: Optional[Dict[str, Any]] = None


class InvestigateResponse(BaseModel):
    investigation_id: str
    status: str
    root_cause: str
    confidence: float
    evidence: list
    recommended_fixes: list
    hypotheses: list
    report_markdown: str
    trace: list
    artifacts: list
    warnings: list
    duration_ms: int
