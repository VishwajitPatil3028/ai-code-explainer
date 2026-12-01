import time
import json

import httpx


class AIExplainerClient:

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")
        self.endpoint = f"{self.base_url}/api/v1/explain"

    async def explain(
        self,
        code: str,
        language: str,
    ) -> dict:

        payload = {
            "code": code,
            "language": language,
        }

        start_time = time.perf_counter()

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                self.endpoint,
                json=payload,
            )

        latency = time.perf_counter() - start_time

        response.raise_for_status()

        result = response.json()

        explanation = result.get("explanation", "")

        if isinstance(explanation, dict):
            explanation_text = json.dumps(
                explanation,
                indent=2,
                ensure_ascii=False,
            )
        else:
            explanation_text = str(explanation)

        # Extract token usage from the API response
        token_usage = result.get("token_usage", {})

        input_tokens = token_usage.get("input_tokens", 0)
        output_tokens = token_usage.get("output_tokens", 0)
        total_tokens = token_usage.get("total_tokens", 0)

        return {
            "explanation": explanation_text,
            "response": result,
            "latency_seconds": latency,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
        }
