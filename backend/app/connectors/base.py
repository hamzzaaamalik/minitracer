from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, List, Any
from app.models import (
    LogEntry,
    MetricQueryResult,
    DeployEvent,
    ServiceDependency,
    ChangeEvent,
)


class LogsConnector(ABC):
    @abstractmethod
    async def get_logs(
        self,
        service: str,
        start: datetime,
        end: datetime,
        filters: Dict[str, Any] = None,
        limit: int = 100,
    ) -> List[LogEntry]:
        pass


class MetricsConnector(ABC):
    @abstractmethod
    async def get_metrics(
        self, query: str, start: datetime, end: datetime
    ) -> MetricQueryResult:
        pass


class TracesConnector(ABC):
    @abstractmethod
    async def get_traces(
        self, service: str, start: datetime, end: datetime, limit: int = 50
    ) -> List[Dict[str, Any]]:
        pass


class DeploysConnector(ABC):
    @abstractmethod
    async def get_deploys(
        self, service: str, since: datetime, environment: str = "prod"
    ) -> List[DeployEvent]:
        pass


class ChangesConnector(ABC):
    @abstractmethod
    async def get_changes(
        self, service: str, since: datetime
    ) -> List[ChangeEvent]:
        pass


class DependenciesConnector(ABC):
    @abstractmethod
    async def get_dependencies(self, service: str) -> ServiceDependency:
        pass
