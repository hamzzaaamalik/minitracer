from abc import ABC, abstractmethod
from typing import List, Optional
from app.models import Artifact, ArtifactType


class ArtifactStore(ABC):
    @abstractmethod
    async def create(self, artifact: Artifact) -> Artifact:
        pass

    @abstractmethod
    async def get(self, artifact_id: str) -> Optional[Artifact]:
        pass

    @abstractmethod
    async def list_by_investigation(self, investigation_id: str) -> List[Artifact]:
        pass

    @abstractmethod
    async def list_by_type(
        self, investigation_id: str, artifact_type: ArtifactType
    ) -> List[Artifact]:
        pass
