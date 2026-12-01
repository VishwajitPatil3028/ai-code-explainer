from evaluation.evaluation_runner import EvaluationRunner


class FakeMetric:
    def __init__(self, score):
        self.score = score
        self.reason = "Mock evaluation reason"

    def measure(self, test_case):
        pass

    def is_successful(self):
        return self.score >= 0.5


def test_evaluation_runner_tracks_token_usage(monkeypatch):
    runner = EvaluationRunner()

    # Replace DeepEval metrics with mock metrics.
    fake_metrics = [
        ("Code Understanding Accuracy", FakeMetric(0.9)),
        ("Factual Correctness", FakeMetric(0.8)),
        ("Completeness", FakeMetric(0.85)),
        ("Hallucination Detection", FakeMetric(0.95)),
    ]

    monkeypatch.setattr(
        runner,
        "quality_metrics",
        fake_metrics,
    )

    result = runner.evaluate_case(
        code="def add(a, b): return a + b",
        expected_behavior="Returns the sum of two numbers.",
        generated_explanation="The function adds a and b.",
        latency_seconds=2.4,
        input_tokens=1200,
        output_tokens=500,
    )

    # Verify token usage
    performance = result["performance"]

    assert performance["input_tokens"] == 1200
    assert performance["output_tokens"] == 500
    assert performance["total_tokens"] == 1700

    # Verify latency
    assert performance["latency_seconds"] == 2.4

    # Verify cost calculation using current configured rates
    assert performance["estimated_cost_usd"] == 0.00048

    # Verify overall quality score
    expected_quality = 0.30 * 0.9 + 0.30 * 0.8 + 0.20 * 0.85 + 0.20 * 0.95

    assert result["overall_quality_score"] == round(
        expected_quality,
        4,
    )
