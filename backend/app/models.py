"""Core Pydantic models for Mini Tracer"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


# ============================================================================
# Alert Models
# ============================================================================


class TimeWindow(BaseModel):
    """Time window for alert analysis"""
    start: datetime
    end: datetime


class NormalizedAlert(BaseModel):
    """Canonical alert format"""
    alert_id: str
    alert_type: Literal["error_rate_spike", "pipeline_failure", "latency_spike"]
    title: str
    service: str
    environment: Literal["prod", "staging", "dev"]
    severity: Literal["sev1", "sev2", "sev3"]
    timestamp: datetime
    window: TimeWindow
    tags: Dict[str, str] = Field(default_factory=dict)
    raw: Dict[str, Any] = Field(default_factory=dict)

    model_config = {
        "json_schema_extra": {
            "example": {
                "alert_id": "alert-2024-001",
                "alert_type": "error_rate_spike",
                "title": "5xx rate above threshold",
                "service": "payment-api",
                "environment": "prod",
                "severity": "sev1",
                "timestamp": "2024-01-15T14:23:00Z",
                "window": {
                    "start": "2024-01-15T14:00:00Z",
                    "end": "2024-01-15T14:30:00Z"
                },
                "tags": {"team": "payments", "region": "us-west-2"}
            }
        }
    }


# ============================================================================
# Artifact Models
# ============================================================================


class ArtifactType(str, Enum):
    """Types of artifacts stored during investigation"""
    NORMALIZED_ALERT = "normalized_alert"
    CONTEXT_ENRICHMENT = "context_enrichment"
    CORRELATION_REPORT = "correlation_report"
    PROBLEM_FRAME = "problem_frame"
    HYPOTHESIS_LIST = "hypothesis_list"
    HYPOTHESIS_RANKINGS = "hypothesis_rankings"
    INVESTIGATION_RESULT = "investigation_result"
    FINAL_RCA = "final_rca"
    AUDIT_REPORT = "audit_report"
    EVIDENCE = "evidence"


class Artifact(BaseModel):
    """Artifact stored during investigation for auditability"""
    artifact_id: str = Field(default_factory=lambda: f"artifact-{uuid4().hex[:12]}")
    investigation_id: str
    type: ArtifactType
    node_name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    payload: Dict[str, Any]
    metadata: Dict[str, Any] = Field(default_factory=dict)


# ============================================================================
# Investigation Models
# ============================================================================


class InvestigationTrace(BaseModel):
    """Single step in investigation trace"""
    step: str
    artifact_id: Optional[str] = None
    duration_ms: int
    timestamp: datetime
    status: Literal["success", "failed", "skipped"]
    error: Optional[str] = None


class HypothesisVerdict(BaseModel):
    """Verdict for a single hypothesis after investigation"""
    hypothesis_id: str
    title: str
    verdict: Literal["supported", "rejected", "inconclusive"]
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
    evidence_artifact_ids: List[str]
    score: float


class EvidenceSummary(BaseModel):
    """Summary of evidence with artifact reference"""
    artifact_id: str
    type: str
    summary: str
    relevance: Optional[str] = None


class InvestigationResult(BaseModel):
    """Final investigation result returned to user"""
    investigation_id: str
    status: Literal["completed", "partial", "failed"]
    root_cause: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: List[EvidenceSummary]
    recommended_fixes: List[str]
    hypotheses: List[HypothesisVerdict]
    report_markdown: str
    trace: List[InvestigationTrace]
    artifacts: List[str]  # List of artifact IDs
    warnings: List[str]
    created_at: datetime
    completed_at: Optional[datetime] = None
    duration_ms: Optional[int] = None


# ============================================================================
# Connector Response Models
# ============================================================================


class LogEntry(BaseModel):
    """Log entry from logging system"""
    timestamp: datetime
    level: Literal["DEBUG", "INFO", "WARN", "ERROR", "FATAL"]
    message: str
    service: str
    trace_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class MetricDataPoint(BaseModel):
    """Single metric data point"""
    timestamp: datetime
    value: float
    tags: Dict[str, str] = Field(default_factory=dict)


class MetricQueryResult(BaseModel):
    """Result from metrics query"""
    metric_name: str
    data_points: List[MetricDataPoint]
    aggregation: Optional[str] = None


class DeployEvent(BaseModel):
    """Deployment event"""
    deploy_id: str
    service: str
    version: str
    environment: str
    timestamp: datetime
    deployer: str
    status: Literal["success", "failed", "rollback"]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ServiceDependency(BaseModel):
    """Service dependency mapping"""
    service: str
    depends_on: List[str]
    dependency_type: Literal["sync", "async", "data"]


class ChangeEvent(BaseModel):
    """Configuration or feature flag change"""
    change_id: str
    change_type: Literal["config", "feature_flag", "schema"]
    service: str
    timestamp: datetime
    description: str
    diff: Optional[Dict[str, Any]] = None


# ============================================================================
# Configuration Models
# ============================================================================


class InvestigationConfig(BaseModel):
    """Configuration for a single investigation run"""
    top_k_hypotheses: int = Field(default=3, ge=1, le=10)
    max_steps: int = Field(default=100, ge=10, le=500)
    mode: Literal["fast", "thorough"] = "thorough"
    enable_llm_rerank: bool = True
    timeout_seconds: int = Field(default=300, ge=30, le=600)
    replay_mode: bool = False
    llm_provider: Literal["openai", "mock"] = "openai"
