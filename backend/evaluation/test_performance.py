from evaluation.evaluators.performance_evaluator import (
    PerformanceEvaluator,
)


evaluator = PerformanceEvaluator()

result = evaluator.evaluate(
    latency_seconds=2.45,
    input_tokens=1200,
    output_tokens=500,
    input_cost_per_million=0.15,
    output_cost_per_million=0.60,
)

print("Latency:", result.latency_seconds, "seconds")
print("Input tokens:", result.input_tokens)
print("Output tokens:", result.output_tokens)
print("Total tokens:", result.total_tokens)
print("Estimated cost:", result.estimated_cost_usd, "USD")