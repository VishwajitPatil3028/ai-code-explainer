from deepeval.metrics import HallucinationMetric


hallucination_metric = HallucinationMetric(
    threshold=0.3,
    include_reason=True,
)