from datetime import datetime, timezone

from app.graphs.state import CodeExplainerState


def record_explanation_history(state: CodeExplainerState) -> dict:
    """Record the current explanation in session history."""

    current_explanation = state.get("explanation")

    if not current_explanation:
        return {}

    history_entry = {
        "code": state["code"],
        "language": state["language"],
        "explanation": current_explanation,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    history = state.get("history", [])

    return {"history": history + [history_entry]}
