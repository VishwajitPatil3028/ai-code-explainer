from typing import TypedDict, Optional, List, Dict, Any


class CodeExplainerState(TypedDict):
    session_id: str
    code: str
    language: str

    ast_analysis: Optional[Dict[str, Any]]
    explanation: Optional[Dict[str, Any]]

    input_tokens: int
    output_tokens: int
    total_tokens: int

    history: List[Dict[str, Any]]
