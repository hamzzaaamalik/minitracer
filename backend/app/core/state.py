from typing import TypedDict, List, Dict, Any, Optional
from datetime import datetime


class InvestigationState(TypedDict, total=False):
    investigation_id: str
    correlation_id: str
    start_time: datetime
    inv_config: Dict[str, Any]

    raw_alert: Dict[str, Any]
    normalized_alert: Optional[Dict[str, Any]]

    context: Optional[Dict[str, Any]]
    correlations: Optional[Dict[str, Any]]
    problem_frame: Optional[str]

    hypotheses: List[Dict[str, Any]]
    ranked_hypotheses: List[Dict[str, Any]]
    investigation_results: List[Dict[str, Any]]

    root_cause: Optional[str]
    confidence: float
    evidence: List[Dict[str, Any]]
    recommended_fixes: List[str]
    report_markdown: Optional[str]

    trace: List[Dict[str, Any]]
    artifacts: List[str]
    warnings: List[str]

    current_step: str
    status: str
    error: Optional[str]
