from app.graphs.state import CodeExplainerState


def merge_results(state: CodeExplainerState) -> dict:
    """Merge token usage from explanation and optimization branches."""

    explanation_input = state.get("explanation_input_tokens", 0)
    explanation_output = state.get("explanation_output_tokens", 0)
    explanation_total = state.get("explanation_total_tokens", 0)

    optimization_input = state.get("optimization_input_tokens", 0)
    optimization_output = state.get("optimization_output_tokens", 0)
    optimization_total = state.get("optimization_total_tokens", 0)

    return {
        "input_tokens": explanation_input + optimization_input,
        "output_tokens": explanation_output + optimization_output,
        "total_tokens": explanation_total + optimization_total,
    }
