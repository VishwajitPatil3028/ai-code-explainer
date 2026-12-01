from deepeval.test_case import LLMTestCase

from evaluation.metrics.code_understanding import (
    code_understanding_metric,
)


code = """
def add(a, b):
    return a + b
"""

expected_behavior = """
The add function accepts two parameters, a and b,
and returns their sum.
"""

generated_explanation = """
The function is named add. It accepts two arguments,
a and b, and returns the result of adding them together.
"""


test_case = LLMTestCase(
    input=code,
    actual_output=generated_explanation,
    expected_output=expected_behavior,
)

code_understanding_metric.measure(test_case)

print("Score:", code_understanding_metric.score)
print("Reason:", code_understanding_metric.reason)
print("Success:", code_understanding_metric.is_successful())