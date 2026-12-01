from deepeval.test_case import LLMTestCase

from evaluation.metrics.completeness import completeness_metric


code = """
numbers = [1, 2, 3, 4]
total = 0

for number in numbers:
    if number % 2 == 0:
        total += number

print(total)
"""

expected_behavior = """
The code iterates through a list of numbers. It checks whether
each number is even and adds only even numbers to the total.
Finally, it prints the sum of the even numbers, which is 6.
"""

generated_explanation = """
The code creates a list of numbers and initializes total to zero.
It iterates through the list and checks whether each number is even.
If the number is even, it adds it to total.
Finally, it prints the total, which is 6.
"""

test_case = LLMTestCase(
    input=code,
    actual_output=generated_explanation,
    expected_output=expected_behavior,
)

completeness_metric.measure(test_case)

print("Score:", completeness_metric.score)
print("Reason:", completeness_metric.reason)
print("Success:", completeness_metric.is_successful())