import asyncio
import json
import statistics
from datetime import datetime
from pathlib import Path

from evaluation.ai_explainer_client import AIExplainerClient
from evaluation.evaluation_runner import EvaluationRunner

BASE_DIR = Path(__file__).parent
DATASET_PATH = BASE_DIR / "datasets" / "code_explanation_cases.json"
REPORTS_DIR = BASE_DIR / "reports"


async def run_dataset_evaluation():

    # Load the golden dataset
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    client = AIExplainerClient()
    evaluator = EvaluationRunner()

    results = []
    latencies = []

    print(f"Total test cases: {len(dataset)}")

    for index, case in enumerate(dataset, start=1):

        case_id = case["id"]

        print("\n" + "=" * 60)
        print(f"Running test case {index}/{len(dataset)}: {case_id}")
        print("=" * 60)

        try:
            # Call our actual AI Code Explainer API
            api_result = await client.explain(
                code=case["code"],
                language=case["language"],
            )

            generated_explanation = api_result["explanation"]
            latency = api_result["latency_seconds"]

            input_tokens = api_result["input_tokens"]
            output_tokens = api_result["output_tokens"]
            total_tokens = api_result["total_tokens"]

            print(f"API Latency: {latency:.3f} seconds")
            print(f"Input Tokens: {input_tokens}")
            print(f"Output Tokens: {output_tokens}")
            print(f"Total Tokens: {total_tokens}")

            # Evaluate the generated explanation
            evaluation_result = evaluator.evaluate_case(
                code=case["code"],
                expected_behavior=case["expected_behavior"],
                generated_explanation=generated_explanation,
                latency_seconds=latency,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )

            latencies.append(latency)

            case_result = {
                "case_id": case_id,
                "category": case.get("category"),
                "language": case["language"],
                "code": case["code"],
                "expected_behavior": case["expected_behavior"],
                "generated_explanation": generated_explanation,
                "token_usage": {
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": total_tokens,
                },
                "evaluation": evaluation_result,
                "status": "success",
            }

            results.append(case_result)

            print(
                "Overall Quality:",
                evaluation_result["overall_quality_score"],
            )

        except Exception as error:

            print(f"Failed to evaluate {case_id}: {error}")

            results.append(
                {
                    "case_id": case_id,
                    "category": case.get("category"),
                    "language": case.get("language"),
                    "status": "failed",
                    "error": str(error),
                }
            )

    # Aggregate successful evaluations
    successful_results = [
        result for result in results
        if result["status"] == "success"
    ]

    failed_results = [
        result for result in results
        if result["status"] == "failed"
    ]

    if successful_results:

        overall_scores = [
            result["evaluation"]["overall_quality_score"]
            for result in successful_results
        ]

        metric_names = [
            "Code Understanding Accuracy",
            "Factual Correctness",
            "Completeness",
            "Hallucination Detection",
        ]

        average_metrics = {}

        for metric_name in metric_names:

            scores = [
                result["evaluation"]["metrics"][metric_name]["score"]
                for result in successful_results
            ]

            average_metrics[metric_name] = round(
                statistics.mean(scores),
                4,
            )

        average_quality = round(
            statistics.mean(overall_scores),
            4,
        )

        average_latency = round(
            statistics.mean(latencies),
            3,
        )

        # Token usage aggregation
        input_token_counts = [
            result["token_usage"]["input_tokens"]
            for result in successful_results
        ]

        output_token_counts = [
            result["token_usage"]["output_tokens"]
            for result in successful_results
        ]

        total_token_counts = [
            result["token_usage"]["total_tokens"]
            for result in successful_results
        ]

        total_input_tokens = sum(input_token_counts)
        total_output_tokens = sum(output_token_counts)
        total_tokens = sum(total_token_counts)

        average_input_tokens = round(
            statistics.mean(input_token_counts),
            2,
        )

        average_output_tokens = round(
            statistics.mean(output_token_counts),
            2,
        )

        average_total_tokens = round(
            statistics.mean(total_token_counts),
            2,
        )

        summary = {
            "total_cases": len(dataset),
            "successful_cases": len(successful_results),
            "failed_cases": len(failed_results),
            "average_overall_quality": average_quality,
            "average_metrics": average_metrics,
            "average_latency_seconds": average_latency,
            "latencies_seconds": latencies,
            "token_usage": {
                "total_input_tokens": total_input_tokens,
                "total_output_tokens": total_output_tokens,
                "total_tokens": total_tokens,
                "average_input_tokens_per_case": average_input_tokens,
                "average_output_tokens_per_case": average_output_tokens,
                "average_total_tokens_per_case": average_total_tokens,
            },
        }

    else:

        summary = {
            "total_cases": len(dataset),
            "successful_cases": 0,
            "failed_cases": len(failed_results),
            "average_overall_quality": None,
            "average_metrics": {},
            "average_latency_seconds": None,
            "latencies_seconds": [],
            "token_usage": {
                "total_input_tokens": 0,
                "total_output_tokens": 0,
                "total_tokens": 0,
                "average_input_tokens_per_case": 0,
                "average_output_tokens_per_case": 0,
                "average_total_tokens_per_case": 0,
            },
        }

    # Build final report
    report = {
        "evaluation_timestamp": datetime.now().isoformat(),
        "summary": summary,
        "results": results,
    }

    # Create reports directory
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # Save timestamped report
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    report_path = REPORTS_DIR / f"evaluation_{timestamp}.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    # Print summary
    print("\n")
    print("=" * 60)
    print("DATASET EVALUATION SUMMARY")
    print("=" * 60)

    print(f"Total cases: {summary['total_cases']}")
    print(f"Successful: {summary['successful_cases']}")
    print(f"Failed: {summary['failed_cases']}")

    print(
        f"Average Overall Quality: "
        f"{summary['average_overall_quality']}"
    )

    print("\nAverage Metric Scores:")

    for metric_name, score in summary["average_metrics"].items():
        print(f"{metric_name}: {score}")

    print(
        f"\nAverage API Latency: "
        f"{summary['average_latency_seconds']} seconds"
    )

    print("\nToken Usage:")

    token_usage = summary["token_usage"]

    print(f"Total Input Tokens: {token_usage['total_input_tokens']}")
    print(f"Total Output Tokens: {token_usage['total_output_tokens']}")
    print(f"Total Tokens: {token_usage['total_tokens']}")

    print(
        f"Average Input Tokens/Case: "
        f"{token_usage['average_input_tokens_per_case']}"
    )

    print(
        f"Average Output Tokens/Case: "
        f"{token_usage['average_output_tokens_per_case']}"
    )

    print(
        f"Average Total Tokens/Case: "
        f"{token_usage['average_total_tokens_per_case']}"
    )

    print(f"\nReport saved at: {report_path}")


if __name__ == "__main__":
    asyncio.run(run_dataset_evaluation())