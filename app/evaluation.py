import json

from datetime import datetime, timezone
from pathlib import Path


EVALUATION_FILE = Path(
    "logs/workflow_evaluations.jsonl"
)


def evaluate_workflow(
    thread_id: str,
    result: dict
) -> dict:

    workflow_status = result.get(
        "workflow_status", "UNKNOWN"
    )

    retry_count = result.get(
        "retry_count", 0
    )

    return {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "thread_id": thread_id,

        "workflow_status": workflow_status,

        "delivery_status": result.get(
            "delivery_status", "UNKNOWN"
        ),

        "output_valid": result.get(
            "development_output_valid"
        ),

        "review_approved": result.get(
            "review_approved", False
        ),

        "tests_passed": result.get(
            "tests_passed", False
        ),

        "retry_count": retry_count,

        "project_version": result.get(
            "project_version", 0
        ),

        "success": workflow_status == "SUCCESS",

        "first_pass_success": (
            workflow_status == "SUCCESS"
            and retry_count == 0
        )
    }


def save_evaluation(evaluation: dict):

    EVALUATION_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with EVALUATION_FILE.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            json.dumps(evaluation) + "\n"
        )


def load_evaluations() -> list[dict]:

    if not EVALUATION_FILE.exists():
        return []

    records = {}

    with EVALUATION_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if line.strip():

                record = json.loads(line)

                records[record["thread_id"]] = record

    return list(records.values())


def calculate_evaluation_metrics(
    evaluations: list[dict]
) -> dict:

    total = len(evaluations)

    if total == 0:
        return {"total_workflows": 0}

    successful = sum(
        record["success"]
        for record in evaluations
    )

    delivered = sum(
        record["delivery_status"] == "DELIVERED"
        for record in evaluations
    )

    first_pass = sum(
        record["first_pass_success"]
        for record in evaluations
    )

    review_approved = sum(
        record["review_approved"]
        for record in evaluations
    )

    tests_passed = sum(
        record["tests_passed"]
        for record in evaluations
    )

    total_retries = sum(
        record["retry_count"]
        for record in evaluations
    )

    return {
        "total_workflows": total,

        "successful_workflows": successful,

        "success_rate": round(
            successful / total * 100, 2
        ),

        "delivery_rate": round(
            delivered / total * 100, 2
        ),

        "first_pass_success_rate": round(
            first_pass / total * 100, 2
        ),

        "review_approval_rate": round(
            review_approved / total * 100, 2
        ),

        "test_pass_rate": round(
            tests_passed / total * 100, 2
        ),

        "average_retries": round(
            total_retries / total, 2
        )
    }