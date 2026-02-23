import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from app.models import Artifact, ArtifactType, InvestigationResult
from .artifact_store import ArtifactStore
from .investigation_store import InvestigationStore


class SQLiteArtifactStore(ArtifactStore):
    def __init__(self, db_path: str):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS artifacts (
                    artifact_id TEXT PRIMARY KEY,
                    investigation_id TEXT NOT NULL,
                    type TEXT NOT NULL,
                    node_name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    metadata TEXT
                )
            """)
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_investigation ON artifacts(investigation_id)"
            )

    async def create(self, artifact: Artifact) -> Artifact:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO artifacts (artifact_id, investigation_id, type, node_name, created_at, payload, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    artifact.artifact_id,
                    artifact.investigation_id,
                    artifact.type.value,
                    artifact.node_name,
                    artifact.created_at.isoformat(),
                    json.dumps(artifact.payload),
                    json.dumps(artifact.metadata),
                ),
            )
        return artifact

    async def get(self, artifact_id: str) -> Optional[Artifact]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM artifacts WHERE artifact_id = ?", (artifact_id,)
            )
            row = cursor.fetchone()
            if not row:
                return None
            return Artifact(
                artifact_id=row["artifact_id"],
                investigation_id=row["investigation_id"],
                type=ArtifactType(row["type"]),
                node_name=row["node_name"],
                created_at=datetime.fromisoformat(row["created_at"]),
                payload=json.loads(row["payload"]),
                metadata=json.loads(row["metadata"]) if row["metadata"] else {},
            )

    async def list_by_investigation(self, investigation_id: str) -> List[Artifact]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM artifacts WHERE investigation_id = ? ORDER BY created_at",
                (investigation_id,),
            )
            return [
                Artifact(
                    artifact_id=row["artifact_id"],
                    investigation_id=row["investigation_id"],
                    type=ArtifactType(row["type"]),
                    node_name=row["node_name"],
                    created_at=datetime.fromisoformat(row["created_at"]),
                    payload=json.loads(row["payload"]),
                    metadata=json.loads(row["metadata"]) if row["metadata"] else {},
                )
                for row in cursor.fetchall()
            ]

    async def list_by_type(
        self, investigation_id: str, artifact_type: ArtifactType
    ) -> List[Artifact]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM artifacts WHERE investigation_id = ? AND type = ? ORDER BY created_at",
                (investigation_id, artifact_type.value),
            )
            return [
                Artifact(
                    artifact_id=row["artifact_id"],
                    investigation_id=row["investigation_id"],
                    type=ArtifactType(row["type"]),
                    node_name=row["node_name"],
                    created_at=datetime.fromisoformat(row["created_at"]),
                    payload=json.loads(row["payload"]),
                    metadata=json.loads(row["metadata"]) if row["metadata"] else {},
                )
                for row in cursor.fetchall()
            ]


class SQLiteInvestigationStore(InvestigationStore):
    def __init__(self, db_path: str):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS investigations (
                    investigation_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    root_cause TEXT,
                    confidence REAL,
                    report_markdown TEXT,
                    data TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    completed_at TEXT,
                    duration_ms INTEGER
                )
            """)

    async def create(self, investigation: InvestigationResult) -> InvestigationResult:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO investigations (investigation_id, status, root_cause, confidence,
                    report_markdown, data, created_at, completed_at, duration_ms)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    investigation.investigation_id,
                    investigation.status,
                    investigation.root_cause,
                    investigation.confidence,
                    investigation.report_markdown,
                    investigation.model_dump_json(),
                    investigation.created_at.isoformat(),
                    investigation.completed_at.isoformat()
                    if investigation.completed_at
                    else None,
                    investigation.duration_ms,
                ),
            )
        return investigation

    async def get(self, investigation_id: str) -> Optional[InvestigationResult]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT data FROM investigations WHERE investigation_id = ?",
                (investigation_id,),
            )
            row = cursor.fetchone()
            if not row:
                return None
            return InvestigationResult.model_validate_json(row["data"])

    async def update(self, investigation: InvestigationResult) -> InvestigationResult:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                UPDATE investigations
                SET status = ?, root_cause = ?, confidence = ?, report_markdown = ?,
                    data = ?, completed_at = ?, duration_ms = ?
                WHERE investigation_id = ?
            """,
                (
                    investigation.status,
                    investigation.root_cause,
                    investigation.confidence,
                    investigation.report_markdown,
                    investigation.model_dump_json(),
                    investigation.completed_at.isoformat()
                    if investigation.completed_at
                    else None,
                    investigation.duration_ms,
                    investigation.investigation_id,
                ),
            )
        return investigation

    async def list_recent(self, limit: int = 20) -> List[InvestigationResult]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT data FROM investigations ORDER BY created_at DESC LIMIT ?",
                (limit,),
            )
            return [
                InvestigationResult.model_validate_json(row["data"])
                for row in cursor.fetchall()
            ]
