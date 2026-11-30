from app.graphs.ast_node import analyze_python_code


def test_analyze_python_code():
    state = {
        "session_id": "test-session",
        "code": """
import math

class Calculator:
    def add(self, a, b):
        return a + b

def square(n):
    return n * n
""",
        "language": "python",
        "ast_analysis": None,
        "explanation": None,
        "history": [],
    }

    result = analyze_python_code(state)
    analysis = result["ast_analysis"]

    assert analysis["supported"] is True
    assert "add" in analysis["functions"]
    assert "square" in analysis["functions"]
    assert "Calculator" in analysis["classes"]
    assert "math" in analysis["imports"]
    assert analysis["function_count"] == 2
    assert analysis["class_count"] == 1


def test_ast_not_supported_for_javascript():
    state = {
        "session_id": "test-session",
        "code": "function add(a, b) { return a + b; }",
        "language": "javascript",
        "ast_analysis": None,
        "explanation": None,
        "history": [],
    }

    result = analyze_python_code(state)

    assert result["ast_analysis"]["supported"] is False


def test_ast_handles_syntax_error():
    state = {
        "session_id": "test-session",
        "code": "def add(a, b)\n    return a + b",
        "language": "python",
        "ast_analysis": None,
        "explanation": None,
        "history": [],
    }

    result = analyze_python_code(state)

    assert "error" in result["ast_analysis"]
    assert result["ast_analysis"]["line"] == 1