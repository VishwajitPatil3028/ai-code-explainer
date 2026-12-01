from deepeval.test_case import LLMTestCase

from evaluation.metrics.factual_correctness import (
    factual_correctness_metric,
)


code = """
def is_even(number):
    return number % 2 == 0
"""

expected_behavior = """
The function accepts a number and returns True if the number
is divisible by 2, otherwise False.
"""

generated_explanation = """
The function is named is_even. It accepts one number as input.
It uses the modulo operator to check whether the number is divisible
by 2. It returns True for even numbers and False for odd numbers.
"""

test_case = LLMTestCase(
    input=code,
    actual_output=generated_explanation,
    expected_output=expected_behavior,
)

factual_correctness_metric.measure(test_case)

print("Score:", factual_correctness_metric.score)
print("Reason:", factual_correctness_metric.reason)
print("Success:", factual_correctness_metric.is_successful())