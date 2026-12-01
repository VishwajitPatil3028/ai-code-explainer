from datetime import datetime, timezone

from app.graphs.state import CodeExplainerState


def record_explanation_history(state: CodeExplainerState) -> dict:
    """Record explanation and optimization in session history."""

    current_explanation = state.get("explanation")

    if not current_explanation:
        return {}

    optimized_code = state.get("optimized_code")
    optimization_notes = state.get("optimization_notes")


    history_entry = {
        "code": state["code"],
        "language": state["language"],
        "explanation": current_explanation,
        "optimized_code": optimized_code or "",
        "optimization_notes": optimization_notes or [],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    history = state.get("history", [])

    return {"history": history + [history_entry]}
