from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
import pytest
from app.graphs.graph import build_explanation_graph
from app.graphs.explanation_node import explanation_service
from app.schemas.explanation import ExplainResponse


async def mock_explain(request, ast_analysis=None):
    return ExplainResponse(
        language=request.language,
        explanation=f"Explanation for: {request.code}",
        summary=f"Summary for: {request.code}",
        key_points=["Test point"],
        execution_flow=["Step 1"],
        complexity={
            "time": "O(1)",
            "space": "O(1)",
            "reasoning": "Test complexity",
        },
    )

@pytest.mark.asyncio
async def test_history_persists_across_graph_invocations(monkeypatch):
    monkeypatch.setattr(
        explanation_service,
        "explain",
        mock_explain,
    )

    async with AsyncSqliteSaver.from_conn_string(":memory:") as checkpointer:
        graph = build_explanation_graph(checkpointer=checkpointer)

        config = {
            "configurable": {
                "thread_id": "test-session-123",
            }
        }

        # First invocation
        first_state = {
            "session_id": "test-session-123",
            "code": "print('First')",
            "language": "python",
            "ast_analysis": None,
            "explanation": None,
        }

        first_result = await graph.ainvoke(first_state, config=config)

        assert len(first_result["history"]) == 1
        assert first_result["history"][0]["code"] == "print('First')"

        # Second invocation using the same session
        second_state = {
            "session_id": "test-session-123",
            "code": "print('Second')",
            "language": "python",
            "ast_analysis": None,
            "explanation": None,
        }

        second_result = await graph.ainvoke(second_state, config=config)

        assert len(second_result["history"]) == 2
        assert second_result["history"][0]["code"] == "print('First')"
        assert second_result["history"][1]["code"] == "print('Second')"