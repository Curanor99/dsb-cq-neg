import csv
import json
import random
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import duckdb

from custom_scripts.duckdb.common import get_connection

WARMUP_RUNS = 1
MEASURED_RUNS = 3
RANDOM_SEED = 42

TIMEOUT = 1200000

PROJECT_ROOT = Path(__file__).resolve().parents[2]
WORKLOAD_DIR = PROJECT_ROOT / "workload"
OUTPUT_DIR = PROJECT_ROOT / "results_old" / "duckdb"


def execute_query(connection, query):
    connection.execute(query).fetchall()
    profile = json.loads(connection.get_profiling_information())

    planner_binding_ms = profile.get("planner", {}).get("binding_time", 0) * 1000
    planner_ms = profile.get("planner", {}).get("total_time", 0) * 1000
    optimizer_ms = profile.get("optimizer", {}).get("total_time", 0) * 1000
    physical_planner_ms = (
            profile.get("physical_planner", {}).get("total_time", 0) * 1000
    )

    # approximation according to documentation. cannot be sure if they are really equivalent to PostgreSQL
    planning_ms = (
            planner_binding_ms
            + planner_ms
            + optimizer_ms
            + physical_planner_ms
    )

    execution_ms = (
            profile.get("query", {}).get("total_time", 0) * 1000
    )

    return {
        "planning_ms": planning_ms,
        "execution_ms": execution_ms,
        "server_total_ms": planning_ms + execution_ms,
        "plan": profile,
    }


def run_benchmark(jobs, output_dir, prefix):
    Path(output_dir).mkdir(exist_ok=True, parents=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    runs_file = output_dir / f"{prefix}_runs_{timestamp}.csv"
    summary_file = output_dir / f"{prefix}_summary_{timestamp}.csv"
    plans_file = output_dir / f"{prefix}_plans_{timestamp}.jsonl"

    random.seed(RANDOM_SEED)
    print(f"Loaded {len(jobs)} queries.")
    run_records = []
    connection = get_connection(timeout=TIMEOUT)

    try:
        print("Connection established successfully.")
        print("\nStarting warm-up executions...")

        warmup_jobs = jobs.copy()
        random.shuffle(warmup_jobs)

        for warmup_run in range(1, WARMUP_RUNS + 1):
            print(f"Warm-up {warmup_run}/{WARMUP_RUNS}")

            for job_index, job in enumerate(warmup_jobs):
                print(f"Execute query {job['query_id']} as {job_index + 1}/{len(warmup_jobs)}.")
                try:
                    execute_query(connection, job["query"])
                except duckdb.InterruptException as error:
                    print(f"Query timed out: {job['query_id']}: {error}")
                except Exception as error:
                    print(f"Warm-up failed: {job['query_id']}: {error}")

        print("\nStarting measured executions...")
        for measured_run in range(1, MEASURED_RUNS + 1):
            print(f"Measured run {measured_run}/{MEASURED_RUNS}")
            current_jobs = jobs.copy()
            random.shuffle(current_jobs)

            for job_index, job in enumerate(current_jobs):
                query_id = job["query_id"]
                print(f"Execute query {query_id} as {job_index + 1}/{len(current_jobs)}.")

                record = {
                    "timestamp": datetime.now().isoformat(),
                    "query_id": query_id,
                    "run": measured_run,
                }
                plan_record = {
                    "query_id": job["query_id"],
                    "run": measured_run,
                }

                try:
                    measurements = execute_query(
                        connection,
                        job["query"],
                    )
                    record.update({
                        "planning_ms": measurements["planning_ms"],
                        "execution_ms": measurements["execution_ms"],
                        "server_total_ms": measurements["server_total_ms"],
                        "error": "",
                    })

                    plan_record["plan"] = measurements["plan"]

                    with open(plans_file, "a", encoding="utf-8") as plan_file:
                        json.dump(plan_record, plan_file)
                        plan_file.write("\n")

                except duckdb.InterruptException as error:
                    record["error"] = "Query timeout"
                    print(f"Query timed out: {job['query_id']}: {error}")
                except Exception as error:
                    record["error"] = str(error).replace("\n", "")
                    print(f"Query failed: {job['query_id']}: {error}")

                run_records.append(record)

        print("\nBenchmark execution completed.")

    finally:
        connection.close()

    columns = [
        "timestamp",
        "query_id",
        "run",
        "planning_ms",
        "execution_ms",
        "server_total_ms",
        "error",
    ]

    with runs_file.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(run_records)

    print(f"Individual measurements saved to: {runs_file}")

    grouped = defaultdict(list)

    for record in run_records:
        if record.get("error"):
            continue

        grouped[record["query_id"]].append(record)

    summary_records = []

    for query_id, records in grouped.items():
        summary = {
            "query_id": query_id,
            "successful_runs": len(records),
        }

        for metric in ("planning_ms", "execution_ms", "server_total_ms"):
            values = [
                record[metric]
                for record in records
                if record.get(metric) is not None
            ]

            if not values:
                continue

            summary[f"{metric}_mean"] = statistics.mean(values)
            summary[f"{metric}_median"] = statistics.median(values)
            summary[f"{metric}_stddev"] = (
                statistics.stdev(values) if len(values) >= 2 else 0
            )
            summary[f"{metric}_min"] = min(values)
            summary[f"{metric}_max"] = max(values)

        summary_records.append(summary)

    if summary_records:
        summary_columns = list(dict.fromkeys(
            key for record in summary_records for key in record
        ))

        with summary_file.open(
                "w", newline="", encoding="utf-8"
        ) as output_file:
            writer = csv.DictWriter(
                output_file,
                fieldnames=summary_columns,
            )
            writer.writeheader()
            writer.writerows(summary_records)

        print(f"Summary statistics saved to: {summary_file}")

    print(f"Execution plans saved to: {plans_file}")


def get_queries():
    queries = {}

    for query_file in sorted(WORKLOAD_DIR.rglob("*.sql")):
        query = query_file.read_text(encoding="utf-8")
        query_id = query_file.stem.replace("query", "")

        queries[query_id] = query

    return queries


def main():
    queries = get_queries()

    jobs = [
        {"query_id": query_id, "query": query}
        for query_id, query in queries.items()
    ]

    run_benchmark(jobs, OUTPUT_DIR, "duckdb")


if __name__ == "__main__":
    main()
