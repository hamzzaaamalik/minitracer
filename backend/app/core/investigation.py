from datetime import datetime
from typing import Dict, Any
from uuid import uuid4

from app.config import settings
from app.core.graph import create_investigation_graph
from app.core.state import InvestigationState
from app.models import InvestigationResult, InvestigationTrace
from app.storage import SQLiteArtifactStore, SQLiteInvestigationStore
from app.connectors.mock_impl import (
    MockLogsConnector,
    MockMetricsConnector,
    MockTracesConnector,
    MockDeploysConnector,
    MockChangesConnector,
    MockDependenciesConnector,
)
from app.agents import (
    HypothesisGeneratorAgent,
    HypothesisRankerAgent,
    InvestigatorAgent,
    RCAWriterAgent,
    AuditValidatorAgent,
)
from app.llm.client import LLMClient


class InvestigationOrchestrator:
    def __init__(self):
        self.artifact_store = SQLiteArtifactStore(settings.db_path)
        self.investigation_store = SQLiteInvestigationStore(settings.db_path)

        self.connectors = {
            "logs": MockLogsConnector(settings.mock_data_path),
            "metrics": MockMetricsConnector(settings.mock_data_path),
            "traces": MockTracesConnector(settings.mock_data_path),
            "deploys": MockDeploysConnector(settings.mock_data_path),
            "changes": MockChangesConnector(settings.mock_data_path),
            "dependencies": MockDependenciesConnector(settings.mock_data_path),
        }

        self.llm_client = LLMClient()

        self.agents = {
            "hypothesis_generator": HypothesisGeneratorAgent(self.llm_client),
            "hypothesis_ranker": HypothesisRankerAgent(),
            "investigator": InvestigatorAgent(self.connectors),
            "rca_writer": RCAWriterAgent(self.llm_client),
            "audit_validator": AuditValidatorAgent(),
        }

        self.graph = create_investigation_graph(
            self.artifact_store, self.connectors, self.agents
        )

    async def investigate(
        self, raw_alert: Dict[str, Any], config: Dict[str, Any] = None
    ) -> InvestigationResult:
        investigation_id = f"inv-{uuid4().hex[:12]}"
        start_time = datetime.utcnow()

        if config is None:
            config = {
                "top_k_hypotheses": settings.default_top_k_hypotheses,
                "max_steps": settings.default_max_steps,
                "mode": settings.default_mode,
            }

        initial_state: InvestigationState = {
            "investigation_id": investigation_id,
            "correlation_id": investigation_id,
            "start_time": start_time,
            "inv_config": config,
            "raw_alert": raw_alert,
            "normalized_alert": None,
            "context": None,
            "correlations": None,
            "problem_frame": None,
            "hypotheses": [],
            "ranked_hypotheses": [],
            "investigation_results": [],
            "root_cause": None,
            "confidence": 0.0,
            "evidence": [],
            "recommended_fixes": [],
            "report_markdown": None,
            "trace": [],
            "artifacts": [],
            "warnings": [],
            "current_step": "normalize_alert",
            "status": "running",
            "error": None,
        }

        final_state = await self.graph.ainvoke(initial_state)

        duration_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)

        result = InvestigationResult(
            investigation_id=investigation_id,
            status=final_state.get("status", "completed"),
            root_cause=final_state.get("root_cause", "Unknown"),
            confidence=final_state.get("confidence", 0.0),
            evidence=final_state.get("evidence", []),
            recommended_fixes=final_state.get("recommended_fixes", []),
            hypotheses=final_state.get("investigation_results", []),
            report_markdown=final_state.get("report_markdown", ""),
            trace=final_state.get("trace", []),
            artifacts=final_state.get("artifacts", []),
            warnings=final_state.get("warnings", []),
            created_at=start_time,
            completed_at=datetime.utcnow(),
            duration_ms=duration_ms,
        )

        await self.investigation_store.create(result)

        return result
