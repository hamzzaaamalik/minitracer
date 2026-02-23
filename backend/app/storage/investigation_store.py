from abc import ABC, abstractmethod
from typing import List, Optional
from app.models import InvestigationResult


class InvestigationStore(ABC):
    @abstractmethod
    async def create(self, investigation: InvestigationResult) -> InvestigationResult:
        pass

    @abstractmethod
    async def get(self, investigation_id: str) -> Optional[InvestigationResult]:
        pass

    @abstractmethod
    async def update(self, investigation: InvestigationResult) -> InvestigationResult:
        pass

    @abstractmethod
    async def list_recent(self, limit: int = 20) -> List[InvestigationResult]:
        pass
