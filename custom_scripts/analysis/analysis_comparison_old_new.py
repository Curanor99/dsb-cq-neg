import csv
import statistics
from pathlib import Path

OLD_MEASUREMENTS_FOR_RUNS = Path("results_old/postgres/postgres_runs_20261219_145706.csv")
NEW_MEASUREMENTS_FOR_RUNS = Path("results/postgres/postgres_runs_20261219_151601.csv")


def mean(values):
    return statistics.mean(values) if values else None


def median(values):
    return statistics.median(values) if values else None


def stddev(values):
    return statistics.stdev(values) if len(values) >= 2 else 0.0

old_planning_time = {}
old_execution_time = {}
old_total_time = {}

new_planning_time = {}
new_execution_time = {}
new_total_time = {}

with open(OLD_MEASUREMENTS_FOR_RUNS, "r") as old_measurements_file:
    reader = csv.DictReader(old_measurements_file)

    for row in reader:
        query_id = row["query_id"].strip("0").strip("_")
        planning = float(row["planning_ms"])
        execution = float(row["execution_ms"])
        total = float(row["server_total_ms"])

        if query_id not in old_planning_time:
            old_planning_time[query_id] = [planning]
        else:
            old_planning_time[query_id].append(planning)

        if query_id not in old_execution_time:
            old_execution_time[query_id] = [execution]
        else:
            old_execution_time[query_id].append(execution)

        if query_id not in old_total_time:
            old_total_time[query_id] = [total]
        else:
            old_total_time[query_id].append(total)

with open(NEW_MEASUREMENTS_FOR_RUNS, "r") as new_measurements_file:
    reader = csv.DictReader(new_measurements_file)

    for row in reader:
        query_id = row["query_id"].strip("0").strip("_")
        planning = float(row["planning_ms"])
        execution = float(row["execution_ms"])
        total = float(row["server_total_ms"])

        if query_id not in new_planning_time:
            new_planning_time[query_id] = [planning]
        else:
            new_planning_time[query_id].append(planning)

        if query_id not in new_execution_time:
            new_execution_time[query_id] = [execution]
        else:
            new_execution_time[query_id].append(execution)

        if query_id not in new_total_time:
            new_total_time[query_id] = [total]
        else:
            new_total_time[query_id].append(total)


query_ids_old = sorted([int(query_id) for query_id in old_planning_time.keys()])
query_ids_new = sorted([int(query_id) for query_id in new_planning_time.keys()])

if query_ids_old != query_ids_new:
    raise ValueError("The old and new measurements contain different query ids")

print(",".join(map(str, query_ids_old)))

query_ids = [str(query_id) for query_id in query_ids_old]

print("\nPLANNING\n")
for query_id in query_ids:
    mean_old_planning = round(mean(old_planning_time[query_id]), 2)
    stddev_old_planning = round(stddev(old_planning_time[query_id]), 2)

    mean_new_planning = round(mean(new_planning_time[query_id]), 2)
    stddev_new_planning = round(stddev(new_planning_time[query_id]), 2)

    print(f"${query_id}$ & ${mean_old_planning} \pm {stddev_old_planning}$ & ${mean_new_planning} \pm {stddev_new_planning}$ \\\\")

print("\nEXECUTION\n")
for query_id in query_ids:
    mean_old_execution = round(mean(old_execution_time[query_id]), 2)
    stddev_old_execution = round(stddev(old_execution_time[query_id]), 2)

    mean_new_execution = round(mean(new_execution_time[query_id]), 2)
    stddev_new_execution = round(stddev(new_execution_time[query_id]), 2)

    print(f"${query_id}$ & ${mean_old_execution} \pm {stddev_old_execution}$ & ${mean_new_execution} \pm {stddev_new_execution}$ \\\\")

print("\nTOTAL\n")
for query_id in query_ids:
    mean_old_total = round(mean(old_total_time[query_id]), 2)
    stddev_old_total = round(stddev(old_total_time[query_id]), 2)

    mean_new_total = round(mean(new_total_time[query_id]), 2)
    stddev_new_total = round(stddev(new_total_time[query_id]), 2)

    print(f"${query_id}$ & ${mean_old_total} \pm {stddev_old_total}$ & ${mean_new_total} \pm {stddev_new_total}$ \\\\")