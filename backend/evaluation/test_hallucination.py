from deepeval.test_case import LLMTestCase

from evaluation.metrics.hallucination import hallucination_metric


code = """
def add(a, b):
    return a + b
"""

generated_explanation = """
The function is named add. It accepts two parameters, a and b,
and returns their sum. It does not modify any external data.
"""

test_case = LLMTestCase(
    input=code,
    actual_output=generated_explanation,
    context=[code],
)

hallucination_metric.measure(test_case)

print("Hallucination Score:", hallucination_metric.score)
print("Reason:", hallucination_metric.reason)
print("Success:", hallucination_metric.is_successful())