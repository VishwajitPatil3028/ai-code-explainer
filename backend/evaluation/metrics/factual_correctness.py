from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCaseParams


factual_correctness_metric = GEval(
    name="Factual Correctness",
    criteria="""
    Evaluate whether every factual statement in the generated explanation
    is supported by the supplied source code.

    Focus specifically on:

    1. Function and variable names.
    2. Function parameters and return values.
    3. Conditions and their logical operators.
    4. Loop behaviour and iteration logic.
    5. Data structures and their contents.
    6. Actual output or side effects.
    7. Algorithm behaviour.

    Penalize:
    - Incorrect statements.
    - Contradictions with the source code.
    - Incorrect outputs.
    - Unsupported claims.
    - Incorrect descriptions of execution flow.

    Do not penalize an explanation for omitting minor details.
    Evaluate factual correctness rather than writing style.
    """,
    evaluation_params=[
        LLMTestCaseParams.INPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT,
        LLMTestCaseParams.EXPECTED_OUTPUT,
    ],
    threshold=0.7,
)