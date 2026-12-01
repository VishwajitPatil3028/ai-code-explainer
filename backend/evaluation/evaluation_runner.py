from evaluation.metrics.code_understanding import (
    code_understanding_metric,
)
from evaluation.metrics.factual_correctness import (
    factual_correctness_metric,
)
from evaluation.metrics.completeness import (
    completeness_metric,
)
from evaluation.metrics.hallucination import (
    hallucination_metric,
)
from evaluation.evaluators.performance_evaluator import (
    PerformanceEvaluator,
)

from deepeval.test_case import LLMTestCase


class EvaluationRunner:

    def __init__(self):
        self.performance_evaluator = PerformanceEvaluator()

        self.quality_metrics = [
            ("Code Understanding Accuracy", code_understanding_metric),
            ("Factual Correctness", factual_correctness_metric),
            ("Completeness", completeness_metric),
            ("Hallucination Detection", hallucination_metric),
        ]

    def evaluate_case(
        self,
        code: str,
        expected_behavior: str,
        generated_explanation: str,
        latency_seconds: float = 0.0,
        input_tokens: int = 0,
        output_tokens: int = 0,
    ):

        test_case = LLMTestCase(
            input=code,
            actual_output=generated_explanation,
            expected_output=expected_behavior,
            context=[code],
        )

        metric_results = {}

        # Run DeepEval metrics
        for metric_name, metric in self.quality_metrics:
            metric.measure(test_case)

            metric_results[metric_name] = {
                "score": metric.score,
                "reason": metric.reason,
                "success": metric.is_successful(),
            }

        # Convert hallucination score into a quality score.
        hallucination_quality = metric_results[
            "Hallucination Detection"
        ]["score"]

        understanding = metric_results[
            "Code Understanding Accuracy"
        ]["score"]

        factual_correctness = metric_results[
            "Factual Correctness"
        ]["score"]

        completeness = metric_results[
            "Completeness"
        ]["score"]

        # Weighted overall quality score.
        overall_quality = (
            0.30 * understanding
            + 0.30 * factual_correctness
            + 0.20 * completeness
            + 0.20 * hallucination_quality
        )

        # Performance evaluation
        performance = self.performance_evaluator.evaluate(
            latency_seconds=latency_seconds,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            input_cost_per_million=0.15,
            output_cost_per_million=0.60,
        )

        return {
            "metrics": metric_results,
            "hallucination_quality": hallucination_quality,
            "overall_quality_score": round(overall_quality, 4),
            "performance": {
                "latency_seconds": performance.latency_seconds,
                "input_tokens": performance.input_tokens,
                "output_tokens": performance.output_tokens,
                "total_tokens": performance.total_tokens,
                "estimated_cost_usd": performance.estimated_cost_usd,
            },
        }