from app.graphs.history_node import record_explanation_history


def test_record_first_explanation():
    state = {
        "session_id": "session-123",
        "code": "print('Hello')",
        "language": "python",
        "explanation": {
            "summary": "Prints Hello",
            "explanation": "This code prints Hello to the console.",
        },
        "history": [],
    }

    result = record_explanation_history(state)

    assert len(result["history"]) == 1
    assert result["history"][0]["code"] == "print('Hello')"
    assert result["history"][0]["language"] == "python"
    assert result["history"][0]["explanation"] == state["explanation"]
    assert "timestamp" in result["history"][0]


def test_append_explanation_to_existing_history():
    existing_history = [
        {
            "code": "print('First')",
            "language": "python",
            "explanation": {"summary": "First explanation"},
            "timestamp": "2026-01-01T00:00:00+00:00",
        }
    ]

    state = {
        "session_id": "session-123",
        "code": "print('Second')",
        "language": "python",
        "explanation": {
            "summary": "Second explanation",
        },
        "history": existing_history,
    }

    result = record_explanation_history(state)

    assert len(result["history"]) == 2
    assert result["history"][0] == existing_history[0]
    assert result["history"][1]["code"] == "print('Second')"


def test_no_history_entry_when_explanation_is_missing():
    state = {
        "session_id": "session-123",
        "code": "print('Hello')",
        "language": "python",
        "explanation": None,
        "history": [],
    }

    result = record_explanation_history(state)

    assert result == {}
