import asyncio
import json

from evaluation.ai_explainer_client import AIExplainerClient
from evaluation.evaluation_runner import EvaluationRunner


async def main():

    # Load the golden dataset
    with open(
        "evaluation/datasets/code_explanation_cases.json",
        "r",
        encoding="utf-8",
    ) as file:
        dataset = json.load(file)

    # Use only the first test case for now
    test_case = dataset[0]

    print(f"Running test case: {test_case['id']}")
    print(f"Category: {test_case['category']}")

    # Call the actual AI Code Explainer backend
    client = AIExplainerClient()

    response = await client.explain(
        code=test_case["code"],
        language=test_case["language"],
    )

    generated_explanation = response["explanation"]
    latency = response["latency_seconds"]

    print("\n===== GENERATED EXPLANATION =====")
    print(generated_explanation)

    print(f"\nAPI Latency: {latency:.3f} seconds")

    # Evaluate the real generated explanation
    runner = EvaluationRunner()

    evaluation_result = runner.evaluate_case(
        code=test_case["code"],
        expected_behavior=test_case["expected_behavior"],
        generated_explanation=generated_explanation,
        latency_seconds=latency,
    )

    print("\n===== EVALUATION RESULTS =====")

    for metric_name, metric_result in evaluation_result["metrics"].items():
        print(f"\n{metric_name}")
        print(f"Score: {metric_result['score']}")
        print(f"Success: {metric_result['success']}")
        print(f"Reason: {metric_result['reason']}")

    print("\nOverall Quality Score:")
    print(evaluation_result["overall_quality_score"])

    print("\nPerformance:")
    print(evaluation_result["performance"])


if __name__ == "__main__":
    asyncio.run(main())