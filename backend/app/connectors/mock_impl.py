import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List

from app.models import (
    LogEntry,
    MetricQueryResult,
    MetricDataPoint,
    DeployEvent,
    ServiceDependency,
    ChangeEvent,
)
from .base import (
    LogsConnector,
    MetricsConnector,
    TracesConnector,
    DeploysConnector,
    ChangesConnector,
    DependenciesConnector,
)


class MockLogsConnector(LogsConnector):
    def __init__(self, mock_data_path: str):
        self.data_path = Path(mock_data_path)

    async def get_logs(
        self,
        service: str,
        start: datetime,
        end: datetime,
        filters: Dict[str, Any] = None,
        limit: int = 100,
    ) -> List[LogEntry]:
        logs_file = self.data_path / "logs.jsonl"
        if not logs_file.exists():
            return []

        logs = []
        with open(logs_file) as f:
            for line in f:
                log_data = json.loads(line)
                log_time = datetime.fromisoformat(log_data["timestamp"])
                if (
                    log_data["service"] == service
                    and start <= log_time <= end
                ):
                    logs.append(LogEntry(**log_data))
                if len(logs) >= limit:
                    break
        return logs


class MockMetricsConnector(MetricsConnector):
    def __init__(self, mock_data_path: str):
        self.data_path = Path(mock_data_path)

    async def get_metrics(
        self, query: str, start: datetime, end: datetime
    ) -> MetricQueryResult:
        metrics_file = self.data_path / "metrics.json"
        if not metrics_file.exists():
            return MetricQueryResult(
                metric_name=query, data_points=[], aggregation="avg"
            )

        with open(metrics_file) as f:
            all_metrics = json.load(f)

        if query in all_metrics:
            data = all_metrics[query]
            points = []
            for point in data.get("data_points", []):
                point_time = datetime.fromisoformat(point["timestamp"])
                if start <= point_time <= end:
                    points.append(
                        MetricDataPoint(
                            timestamp=point_time,
                            value=point["value"],
                            tags=point.get("tags", {}),
                        )
                    )
            return MetricQueryResult(
                metric_name=query,
                data_points=points,
                aggregation=data.get("aggregation", "avg"),
            )

        return MetricQueryResult(metric_name=query, data_points=[], aggregation="avg")


class MockTracesConnector(TracesConnector):
    def __init__(self, mock_data_path: str):
        self.data_path = Path(mock_data_path)

    async def get_traces(
        self, service: str, start: datetime, end: datetime, limit: int = 50
    ) -> List[Dict[str, Any]]:
        traces_file = self.data_path / "traces.json"
        if not traces_file.exists():
            return []

        with open(traces_file) as f:
            all_traces = json.load(f)

        traces = []
        for trace in all_traces.get(service, []):
            trace_time = datetime.fromisoformat(trace["timestamp"])
            if start <= trace_time <= end:
                traces.append(trace)
            if len(traces) >= limit:
                break
        return traces


class MockDeploysConnector(DeploysConnector):
    def __init__(self, mock_data_path: str):
        self.data_path = Path(mock_data_path)

    async def get_deploys(
        self, service: str, since: datetime, environment: str = "prod"
    ) -> List[DeployEvent]:
        deploys_file = self.data_path / "deploys.json"
        if not deploys_file.exists():
            return []

        with open(deploys_file) as f:
            all_deploys = json.load(f)

        deploys = []
        for deploy_data in all_deploys:
            if (
                deploy_data["service"] == service
                and deploy_data["environment"] == environment
            ):
                deploy_time = datetime.fromisoformat(deploy_data["timestamp"])
                if deploy_time >= since:
                    deploys.append(DeployEvent(**deploy_data))
        return deploys


class MockChangesConnector(ChangesConnector):
    def __init__(self, mock_data_path: str):
        self.data_path = Path(mock_data_path)

    async def get_changes(self, service: str, since: datetime) -> List[ChangeEvent]:
        changes_file = self.data_path / "changes.json"
        if not changes_file.exists():
            return []

        with open(changes_file) as f:
            all_changes = json.load(f)

        changes = []
        for change_data in all_changes:
            if change_data["service"] == service:
                change_time = datetime.fromisoformat(change_data["timestamp"])
                if change_time >= since:
                    changes.append(ChangeEvent(**change_data))
        return changes


class MockDependenciesConnector(DependenciesConnector):
    def __init__(self, mock_data_path: str):
        self.data_path = Path(mock_data_path)

    async def get_dependencies(self, service: str) -> ServiceDependency:
        deps_file = self.data_path / "dependencies.json"
        if not deps_file.exists():
            return ServiceDependency(
                service=service, depends_on=[], dependency_type="sync"
            )

        with open(deps_file) as f:
            all_deps = json.load(f)

        for dep_data in all_deps:
            if dep_data["service"] == service:
                return ServiceDependency(**dep_data)

        return ServiceDependency(service=service, depends_on=[], dependency_type="sync")
