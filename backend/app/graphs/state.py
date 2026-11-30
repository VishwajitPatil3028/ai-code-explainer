from typing import TypedDict, Optional, List, Dict, Any


class CodeExplainerState(TypedDict):
    session_id: str
    code: str
    language: str

    ast_analysis: Optional[Dict[str, Any]]
    explanation: Optional[Dict[str, Any]]

    history: List[Dict[str, Any]]