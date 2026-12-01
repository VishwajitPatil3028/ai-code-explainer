from typing import TypedDict, Optional, List, Dict, Any


class CodeExplainerState(TypedDict):
    session_id: str
    code: str
    language: str

    ast_analysis: Optional[Dict[str, Any]]
    explanation: Optional[Dict[str, Any]]

    # Code optimization output
    optimized_code: Optional[str]
    optimization_notes: Optional[List[str]]

    # Explanation branch token usage
    explanation_input_tokens: int
    explanation_output_tokens: int
    explanation_total_tokens: int

    # Optimization branch token usage
    optimization_input_tokens: int
    optimization_output_tokens: int
    optimization_total_tokens: int

    # Merged token usage
    input_tokens: int
    output_tokens: int
    total_tokens: int

    history: List[Dict[str, Any]]
