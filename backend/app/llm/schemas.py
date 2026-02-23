HYPOTHESIS_GENERATOR_SCHEMA = {
    "type": "object",
    "properties": {
        "hypotheses": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "reasoning": {"type": "string"},
                    "predicted_evidence": {"type": "array", "items": {"type": "string"}},
                    "priority_guess": {"type": "string", "enum": ["high", "medium", "low"]},
                },
                "required": ["title", "reasoning", "predicted_evidence", "priority_guess"],
            },
        }
    },
    "required": ["hypotheses"],
}

RCA_WRITER_SCHEMA = {
    "type": "object",
    "properties": {
        "root_cause": {"type": "string"},
        "confidence": {"type": "number", "minimum": 0.0, "maximum": 1.0},
        "confidence_reasoning": {"type": "string"},
        "evidence_summary": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "artifact_id": {"type": "string"},
                    "finding": {"type": "string"},
                    "relevance": {"type": "string"},
                },
                "required": ["artifact_id", "finding", "relevance"],
            },
        },
        "recommended_fixes": {"type": "array", "items": {"type": "string"}},
        "limitations": {"type": "string"},
        "next_steps": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "root_cause",
        "confidence",
        "confidence_reasoning",
        "evidence_summary",
        "recommended_fixes",
        "limitations",
    ],
}

HYPOTHESIS_RANKER_SCHEMA = {
    "type": "object",
    "properties": {
        "rankings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "hypothesis_id": {"type": "string"},
                    "adjusted_score": {"type": "number", "minimum": 0.0, "maximum": 1.0},
                    "adjustment_reason": {"type": "string"},
                },
                "required": ["hypothesis_id", "adjusted_score", "adjustment_reason"],
            },
        }
    },
    "required": ["rankings"],
}

LLM_SCHEMAS = {
    "hypothesis_generator": HYPOTHESIS_GENERATOR_SCHEMA,
    "rca_writer": RCA_WRITER_SCHEMA,
    "hypothesis_ranker": HYPOTHESIS_RANKER_SCHEMA,
}
