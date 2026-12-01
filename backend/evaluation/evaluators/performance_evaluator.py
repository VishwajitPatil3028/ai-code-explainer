from dataclasses import dataclass


@dataclass
class PerformanceResult:
    latency_seconds: float
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost_usd: float


class PerformanceEvaluator:
    def evaluate(
        self,
        latency_seconds: float,
        input_tokens: int,
        output_tokens: int,
        input_cost_per_million: float,
        output_cost_per_million: float,
    ) -> PerformanceResult:

        total_tokens = input_tokens + output_tokens

        input_cost = (
            input_tokens / 1_000_000
        ) * input_cost_per_million

        output_cost = (
            output_tokens / 1_000_000
        ) * output_cost_per_million

        total_cost = input_cost + output_cost

        return PerformanceResult(
            latency_seconds=round(latency_seconds, 3),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            estimated_cost_usd=round(total_cost, 8),
        )