import asyncio

from app.schemas.explanation import ExplainRequest
from app.services.explanation_service import ExplanationService


async def main():
    service = ExplanationService()

    request = ExplainRequest(
        language="python",
        code="""def add(a, b):
    return a + b

result = add(10, 20)
print(result)""",
    )

    response = await service.explain(request)

    print("\n========== EXPLANATION ==========")
    print(response.explanation)

    print("\n========== SUMMARY ==========")
    print(response.summary)

    print("\n========== KEY POINTS ==========")
    for point in response.key_points:
        print(f"- {point}")

    print("\n========== COMPLEXITY ==========")
    print(f"Time: {response.complexity.time}")
    print(f"Space: {response.complexity.space}")
    print(f"Reasoning: {response.complexity.reasoning}")


if __name__ == "__main__":
    asyncio.run(main())
