from langgraph.graph import StateGraph, END
from app.core.state import InvestigationState


def create_investigation_graph(artifact_store, connectors, agents):
    from app.nodes import (
        normalize_alert,
        enrich_context,
        correlate_signals,
        frame_problem,
        generate_hypotheses,
        rank_hypotheses,
        investigate,
        write_rca,
        validate_audit,
        return_result,
    )

    workflow = StateGraph(InvestigationState)

    async def normalize_node(state):
        return await normalize_alert(state, artifact_store)

    async def enrich_node(state):
        return await enrich_context(state, connectors, artifact_store)

    async def correlate_node(state):
        return await correlate_signals(state, artifact_store)

    async def frame_node(state):
        return await frame_problem(state, artifact_store)

    async def hypothesize_node(state):
        return await generate_hypotheses(state, agents, artifact_store)

    async def rank_node(state):
        return await rank_hypotheses(state, agents, artifact_store)

    async def investigate_node(state):
        return await investigate(state, agents, artifact_store, connectors)

    async def write_node(state):
        return await write_rca(state, agents, artifact_store)

    async def validate_node(state):
        return await validate_audit(state, agents, artifact_store)

    async def result_node(state):
        return await return_result(state)

    workflow.add_node("normalize_alert", normalize_node)
    workflow.add_node("enrich_context", enrich_node)
    workflow.add_node("correlate_signals", correlate_node)
    workflow.add_node("frame_problem", frame_node)
    workflow.add_node("generate_hypotheses", hypothesize_node)
    workflow.add_node("rank_hypotheses", rank_node)
    workflow.add_node("investigate", investigate_node)
    workflow.add_node("write_rca", write_node)
    workflow.add_node("validate_audit", validate_node)
    workflow.add_node("return_result", result_node)

    workflow.set_entry_point("normalize_alert")
    workflow.add_edge("normalize_alert", "enrich_context")
    workflow.add_edge("enrich_context", "correlate_signals")
    workflow.add_edge("correlate_signals", "frame_problem")
    workflow.add_edge("frame_problem", "generate_hypotheses")
    workflow.add_edge("generate_hypotheses", "rank_hypotheses")
    workflow.add_edge("rank_hypotheses", "investigate")
    workflow.add_edge("investigate", "write_rca")
    workflow.add_edge("write_rca", "validate_audit")
    workflow.add_edge("validate_audit", "return_result")
    workflow.add_edge("return_result", END)

    return workflow.compile()
