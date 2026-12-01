from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCaseParams


completeness_metric = GEval(
    name="Completeness",
    criteria="""
    Evaluate how completely the generated explanation covers
    the important parts of the supplied source code.

    Evaluate whether it explains:

    1. The overall purpose of the code.
    2. Important functions and their responsibilities.
    3. Inputs and outputs.
    4. Important conditions and branching logic.
    5. Loops and iteration behaviour.
    6. Important data structures.
    7. The execution flow.
    8. Important algorithmic steps.

    Consider the expected explanation as a reference for important details.

    A concise explanation can receive a high score if it covers
    the essential behaviour.

    Penalize explanations that omit important logic or explain
    only a small portion of the code.
    """,
    evaluation_params=[
        LLMTestCaseParams.INPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT,
        LLMTestCaseParams.EXPECTED_OUTPUT,
    ],
    threshold=0.7,
)