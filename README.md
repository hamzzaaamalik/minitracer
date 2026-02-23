# Mini Tracer

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-0.0.20-purple.svg)
![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

> AI-powered alert investigation system with LangGraph orchestration, evidence-backed RCA, and full audit trails

Mini Tracer automates the investigation of production incidents by orchestrating multiple AI agents to analyze alerts, generate hypotheses, collect evidence, and produce defensible root cause analyses—all with complete auditability.

---

## Key Features

- **Multi-Agent Pipeline** - LangGraph orchestration with 10 specialized nodes
- **Evidence-Backed RCA** - All claims cite artifact IDs, preventing hallucinations
- **Hybrid Intelligence** - Combines deterministic rules with LLM reasoning
- **Complete Audit Trail** - Every investigation step tracked and replayable
- **Production-Ready** - Error handling, retry logic, structured logging
- **Extensible Connectors** - Clean interfaces for logs, metrics, traces, deploys

---

## Quick Start

### Prerequisites

- Python 3.11+
- OpenAI API key
- Node.js 18+ (optional, for UI)

### Installation

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/minitracer.git
cd minitracer

# Backend setup
cd backend
pip install -r requirements.txt

# Configure OpenAI API key
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Start server
python main.py
```

Server runs on **http://localhost:8000**

### Run Your First Investigation

```bash
curl -X POST http://localhost:8000/api/investigate \
  -H "Content-Type: application/json" \
  -d '{
    "alert": {
      "alert_id": "alert-2024-001",
      "alert_type": "error_rate_spike",
      "title": "5xx error rate spike in payment-api",
      "service": "payment-api",
      "environment": "prod",
      "severity": "sev1",
      "timestamp": "2024-01-15T14:23:00Z",
      "window": {
        "start": "2024-01-15T14:00:00Z",
        "end": "2024-01-15T14:30:00Z"
      },
      "tags": {"team": "payments"}
    }
  }'
```

Or use example alerts:

```bash
curl -X POST http://localhost:8000/api/investigate \
  -H "Content-Type: application/json" \
  -d @examples/alerts/error_rate_spike.json
```

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Alert Input                        │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │  1. Normalize Alert     │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  2. Enrich Context      │  ← Deploys, Dependencies, Changes
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  3. Correlate Signals   │  ← Temporal & Dependency Analysis
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  4. Frame Problem       │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  5. Generate Hypotheses │  ← GPT-4 LLM
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  6. Rank Hypotheses     │  ← Hybrid: Rules + LLM
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  7. Investigate (Loop)  │  ← Evidence Collection
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  8. Write RCA           │  ← GPT-4 with Citations
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  9. Validate Audit      │  ← Check Evidence
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  10. Return Result      │
        └─────────────────────────┘
```

**See [ARCHITECTURE_DESIGN.md](ARCHITECTURE_DESIGN.md) for detailed technical specifications.**

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/investigate` | Run investigation on alert |
| `GET` | `/api/investigations/{id}` | Get investigation result |
| `GET` | `/api/investigations/{id}/artifacts` | List all artifacts for investigation |
| `GET` | `/api/artifacts/{id}` | Get specific artifact payload |
| `GET` | `/api/investigations` | List recent investigations |
| `GET` | `/health` | Health check |

---

## Supported Alert Types

Mini Tracer handles three common production incident patterns:

### 1. Error Rate Spike
```json
{
  "alert_type": "error_rate_spike",
  "title": "5xx error rate above threshold",
  "service": "payment-api",
  "metrics": { "error_rate": 0.45, "threshold": 0.05 }
}
```
**Investigation Focus**: Recent deploys, dependency errors, resource exhaustion

### 2. Pipeline Failure
```json
{
  "alert_type": "pipeline_failure",
  "title": "ETL pipeline failed: schema mismatch",
  "service": "etl-pipeline",
  "metrics": { "expected_row_count": 150000, "actual_row_count": 0 }
}
```
**Investigation Focus**: Schema changes, data quality, upstream failures

### 3. Latency Spike
```json
{
  "alert_type": "latency_spike",
  "title": "API Gateway p95 latency doubled",
  "service": "api-gateway",
  "metrics": { "p95_latency_ms": 850, "baseline_p95_ms": 350 }
}
```
**Investigation Focus**: Dependency latency, resource contention, traffic patterns

---

## Project Structure

```
minitracer/
├── backend/
│   ├── app/
│   │   ├── agents/           # 5 specialized agents (LLM + deterministic)
│   │   ├── api/              # FastAPI routes and schemas
│   │   ├── connectors/       # Data source interfaces (mock + real)
│   │   ├── core/             # LangGraph pipeline orchestration
│   │   ├── llm/              # OpenAI client, prompts, schemas
│   │   ├── models/           # Pydantic data models
│   │   ├── nodes/            # 10 pipeline node implementations
│   │   ├── storage/          # SQLite artifact & investigation stores
│   │   └── utils/            # Logging, timing, validation
│   ├── tests/                # Unit and integration tests
│   └── main.py               # FastAPI application entry point
├── ui/                       # Next.js frontend (optional)
│   ├── src/
│   │   ├── app/              # Next.js app router
│   │   └── components/       # React components
│   └── package.json
├── mock_data/                # Realistic test data (logs, metrics, deploys)
├── examples/
│   ├── alerts/               # Example alert JSONs
│   └── outputs/              # Sample investigation results
├── docs/                     # Additional documentation
└── *.md                      # Documentation files
```

---

## Frontend UI (Optional)

```bash
cd ui
npm install
npm run dev
```

Access at **http://localhost:3000**

**Features:**
- One-click example alerts
- 5-tab results display (Summary, Hypotheses, Evidence, Trace, JSON)
- Clean, professional UI with Tailwind CSS
- Real-time investigation status

---

## Key Differentiators

### 1. **Evidence-Backed RCA**
Every claim in the root cause analysis **must cite an artifact ID**. The audit validator rejects RCAs without proper evidence.

```json
{
  "root_cause": "Database connection pool exhausted after deploy v2.3.1 (artifact: artifact-abc123)",
  "evidence": [
    {
      "artifact_id": "artifact-abc123",
      "finding": "Connection timeout errors increased 45x",
      "relevance": "Direct cause of 5xx errors"
    }
  ]
}
```

### 2. **Hybrid Intelligence**
Combines the best of both approaches:
- **Deterministic Rules**: Deploy correlation, dependency analysis, pattern matching
- **LLM Reasoning**: Creative hypothesis generation, contextual RCA writing
- **Validation**: Automated checks prevent hallucinations

### 3. **Complete Auditability**
Every investigation step creates an artifact:
```
artifact-001 → normalized_alert
artifact-002 → context_enrichment
artifact-003 → correlation_report
artifact-004 → hypothesis_list
artifact-005 → hypothesis_rankings
artifact-006 → investigation_result
artifact-007 → final_rca
artifact-008 → audit_report
```

### 4. **Replay Support**
Re-run investigations deterministically without LLM calls by using stored artifacts.

---

## Configuration

Edit `backend/.env`:

```env
# OpenAI
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_TEMPERATURE=0.1

# Investigation Settings
DEFAULT_TOP_K_HYPOTHESES=3
DEFAULT_MAX_STEPS=100
DEFAULT_MODE=thorough

# Storage
DB_PATH=./data/investigations.db
ARTIFACT_STORE_PATH=./data/artifacts
MOCK_DATA_PATH=../mock_data
```

---

## Example Output

<details>
<summary><b>Click to expand example investigation result</b></summary>

```json
{
  "investigation_id": "inv-a1b2c3d4e5f6",
  "status": "completed",
  "root_cause": "Database connection pool exhausted after deploy v2.3.1. Pool size remained at 10 connections while request rate increased 3x, causing timeout errors (artifact: artifact-abc123)",
  "confidence": 0.85,
  "evidence": [
    {
      "artifact_id": "artifact-abc123",
      "type": "logs",
      "summary": "45 'Connection pool exhausted' errors in 10-minute window",
      "relevance": "Direct evidence of connection pool saturation"
    },
    {
      "artifact_id": "artifact-def456",
      "type": "metrics",
      "summary": "Error rate spiked from 0.01 to 0.45 immediately after deploy",
      "relevance": "Temporal correlation with deploy event"
    },
    {
      "artifact_id": "artifact-ghi789",
      "type": "deploys",
      "summary": "Deploy v2.3.1 occurred 5 minutes before alert",
      "relevance": "Timing suggests deploy introduced regression"
    }
  ],
  "recommended_fixes": [
    "Increase database connection pool from 10 to 20 connections",
    "Add connection pool monitoring and alerting",
    "Review v2.3.1 changes for connection leak patterns",
    "Implement connection pool auto-scaling based on load"
  ],
  "hypotheses": [
    {
      "hypothesis_id": "hyp-0",
      "title": "Database connection pool exhausted",
      "verdict": "supported",
      "confidence": 0.85,
      "reasoning": "Strong evidence from logs, metrics, and deploy timing",
      "evidence_artifact_ids": ["artifact-abc123", "artifact-def456", "artifact-ghi789"],
      "score": 0.9
    },
    {
      "hypothesis_id": "hyp-1",
      "title": "Dependency service degradation",
      "verdict": "rejected",
      "confidence": 0.15,
      "reasoning": "No evidence of downstream service issues",
      "evidence_artifact_ids": [],
      "score": 0.3
    }
  ],
  "warnings": [],
  "trace": [
    {"step": "normalize_alert", "duration_ms": 12, "status": "success"},
    {"step": "enrich_context", "duration_ms": 234, "status": "success"},
    {"step": "correlate_signals", "duration_ms": 45, "status": "success"},
    {"step": "frame_problem", "duration_ms": 8, "status": "success"},
    {"step": "generate_hypotheses", "duration_ms": 2847, "status": "success"},
    {"step": "rank_hypotheses", "duration_ms": 67, "status": "success"},
    {"step": "investigate", "duration_ms": 1523, "status": "success"},
    {"step": "write_rca", "duration_ms": 3102, "status": "success"},
    {"step": "validate_audit", "duration_ms": 23, "status": "success"},
    {"step": "return_result", "duration_ms": 5, "status": "success"}
  ],
  "artifacts": [
    "artifact-abc123", "artifact-def456", "artifact-ghi789",
    "artifact-jkl012", "artifact-mno345", "artifact-pqr678"
  ],
  "created_at": "2024-01-15T14:23:00Z",
  "completed_at": "2024-01-15T14:23:08Z",
  "duration_ms": 8234
}
```

</details>

---

## Development

### Running Tests

```bash
cd backend
pytest
pytest --cov=app tests/
```

### Code Quality

```bash
# Format code
black app/
ruff check app/

# Type checking
mypy app/
```

### Adding New Connectors

See `backend/app/connectors/base.py` for interface definitions. Implement:
- `LogsConnector` - Query logging systems (Datadog, CloudWatch, etc.)
- `MetricsConnector` - Query metrics platforms
- `TracesConnector` - Query distributed traces
- `DeploysConnector` - Query deployment history
- `ChangesConnector` - Query config/feature flag changes
- `DependenciesConnector` - Service dependency mapping

---

## Roadmap

- [ ] Real connector implementations (Datadog, CloudWatch, PagerDuty)
- [ ] Slack integration for alert ingestion
- [ ] GitHub integration for deploy correlation
- [ ] ClickHouse for high-volume artifact storage
- [ ] Replay mode implementation
- [ ] OpenTelemetry tracing
- [ ] Rust-based log parser for performance
- [ ] Multi-tenant support
- [ ] Investigation templates & playbooks

---

## Documentation

- [ARCHITECTURE_DESIGN.md](ARCHITECTURE_DESIGN.md) - Complete technical specification
- [QUICKSTART.md](QUICKSTART.md) - 5-minute getting started guide
- [TEST_GUIDE.md](TEST_GUIDE.md) - Comprehensive testing instructions
- [UI_SETUP.md](UI_SETUP.md) - Frontend setup and usage

---

## Contributing

Contributions are welcome! This is a prototype demonstrating production-ready AI system design.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
