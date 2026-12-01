from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCaseParams


code_understanding_metric = GEval(
    name="Code Understanding Accuracy",
    criteria="""
    Evaluate how accurately the generated explanation understands
    and describes the supplied source code.

    Evaluate the following:

    1. Correctly identifies the purpose of the code.
    2. Correctly describes functions and their parameters.
    3. Correctly explains conditions, loops and execution flow.
    4. Correctly describes return values and output.
    5. Does not make incorrect claims about the code.

    Score highly when the explanation accurately describes the code.
    Penalize incorrect interpretations and misleading explanations.
    """,
    evaluation_params=[
        LLMTestCaseParams.INPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT,
        LLMTestCaseParams.EXPECTED_OUTPUT,
    ],
    threshold=0.7,
)