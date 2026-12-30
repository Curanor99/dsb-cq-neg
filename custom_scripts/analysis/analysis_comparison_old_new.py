import csv
import statistics
from pathlib import Path

OLD_MEASUREMENTS_FOR_RUNS_POSTGRES = Path("results_old/postgres/postgres_runs_20261219_145706.csv")
NEW_MEASUREMENTS_FOR_RUNS_POSTGRES = Path("results/postgres/postgres_runs_20261219_151601.csv")

OLD_MEASUREMENTS_FOR_RUNS_DUCKDB = Path("results_old/duckdb/duckdb_runs_20261219_151526.csv")
NEW_MEASUREMENTS_FOR_RUNS_DUCKDB = Path("results/duckdb/duckdb_runs_20261210_114126.csv")


def mean(values):
    return statistics.mean(values) if values else None


def median(values):
    return statistics.median(values) if values else None


def stddev(values):
    return statistics.stdev(values) if len(values) >= 2 else 0.0

old_planning_time_postgres = {}
old_execution_time_postgres = {}
old_total_time_postgres = {}

new_planning_time_postgres = {}
new_execution_time_postgres = {}
new_total_time_postgres = {}

old_planning_time_duckdb = {}
old_execution_time_duckdb = {}
old_total_time_duckdb = {}

new_planning_time_duckdb = {}
new_execution_time_duckdb = {}
new_total_time_duckdb = {}

with open(OLD_MEASUREMENTS_FOR_RUNS_POSTGRES, "r") as old_measurements_file:
    reader = csv.DictReader(old_measurements_file)

    for row in reader:
        query_id = str(int(row["query_id"].split("_")[0]))
        planning = float(row["planning_ms"])
        execution = float(row["execution_ms"])
        total = float(row["server_total_ms"])

        if query_id not in old_planning_time_postgres:
            old_planning_time_postgres[query_id] = [planning]
        else:
            old_planning_time_postgres[query_id].append(planning)

        if query_id not in old_execution_time_postgres:
            old_execution_time_postgres[query_id] = [execution]
        else:
            old_execution_time_postgres[query_id].append(execution)

        if query_id not in old_total_time_postgres:
            old_total_time_postgres[query_id] = [total]
        else:
            old_total_time_postgres[query_id].append(total)

with open(NEW_MEASUREMENTS_FOR_RUNS_POSTGRES, "r") as new_measurements_file:
    reader = csv.DictReader(new_measurements_file)

    for row in reader:
        query_id = str(int(row["query_id"].split("_")[0]))
        planning = float(row["planning_ms"])
        execution = float(row["execution_ms"])
        total = float(row["server_total_ms"])

        if query_id not in new_planning_time_postgres:
            new_planning_time_postgres[query_id] = [planning]
        else:
            new_planning_time_postgres[query_id].append(planning)

        if query_id not in new_execution_time_postgres:
            new_execution_time_postgres[query_id] = [execution]
        else:
            new_execution_time_postgres[query_id].append(execution)

        if query_id not in new_total_time_postgres:
            new_total_time_postgres[query_id] = [total]
        else:
            new_total_time_postgres[query_id].append(total)

with open(OLD_MEASUREMENTS_FOR_RUNS_DUCKDB, "r") as old_measurements_file:
    reader = csv.DictReader(old_measurements_file)

    for row in reader:
        query_id = row["query_id"].strip("0").strip("_")
        planning = float(row["planning_ms"])
        execution = float(row["execution_ms"])
        total = float(row["server_total_ms"])

        if query_id not in old_planning_time_duckdb:
            old_planning_time_duckdb[query_id] = [planning]
        else:
            old_planning_time_duckdb[query_id].append(planning)

        if query_id not in old_execution_time_duckdb:
            old_execution_time_duckdb[query_id] = [execution]
        else:
            old_execution_time_duckdb[query_id].append(execution)

        if query_id not in old_total_time_duckdb:
            old_total_time_duckdb[query_id] = [total]
        else:
            old_total_time_duckdb[query_id].append(total)

with open(NEW_MEASUREMENTS_FOR_RUNS_DUCKDB, "r") as new_measurements_file:
    reader = csv.DictReader(new_measurements_file)

    for row in reader:
        query_id = row["query_id"].strip("0").strip("_")
        planning = float(row["planning_ms"])
        execution = float(row["execution_ms"])
        total = float(row["server_total_ms"])

        if query_id not in new_planning_time_duckdb:
            new_planning_time_duckdb[query_id] = [planning]
        else:
            new_planning_time_duckdb[query_id].append(planning)

        if query_id not in new_execution_time_duckdb:
            new_execution_time_duckdb[query_id] = [execution]
        else:
            new_execution_time_duckdb[query_id].append(execution)

        if query_id not in new_total_time_duckdb:
            new_total_time_duckdb[query_id] = [total]
        else:
            new_total_time_duckdb[query_id].append(total)


query_ids_old_postgres = sorted([int(query_id) for query_id in old_planning_time_postgres.keys()])
query_ids_new_postgres = sorted([int(query_id) for query_id in new_planning_time_postgres.keys()])
query_ids_old_duckdb = sorted([int(query_id) for query_id in old_planning_time_duckdb.keys()])
query_ids_new_duckdb = sorted([int(query_id) for query_id in new_planning_time_duckdb.keys()])

if query_ids_old_postgres != query_ids_new_postgres or query_ids_new_duckdb != query_ids_old_duckdb or query_ids_new_duckdb != query_ids_new_postgres:
    raise ValueError("The old and new measurements contain different query ids")

print(",".join(map(str, query_ids_old_postgres)))

query_ids = [str(query_id) for query_id in query_ids_old_postgres]

print("\nPLANNING\n")
for query_id in query_ids:
    mean_old_planning_postgres = round(mean(old_planning_time_postgres[query_id]), 2)
    stddev_old_planning_postgres = round(stddev(old_planning_time_postgres[query_id]), 2)
    mean_old_planning_duckdb = round(mean(old_planning_time_duckdb[query_id]), 2)
    stddev_old_planning_duckdb = round(stddev(old_planning_time_duckdb[query_id]), 2)

    mean_new_planning_postgres = round(mean(new_planning_time_postgres[query_id]), 2)
    stddev_new_planning_postgres = round(stddev(new_planning_time_postgres[query_id]), 2)
    mean_new_planning_duckdb = round(mean(new_planning_time_duckdb[query_id]), 2)
    stddev_new_planning_duckdb = round(stddev(new_planning_time_duckdb[query_id]), 2)

    print(f"${query_id}$ & ${mean_old_planning_postgres} \pm {stddev_old_planning_postgres}$ & ${mean_new_planning_postgres} \pm {stddev_new_planning_postgres}$& ${mean_old_planning_duckdb} \pm {stddev_old_planning_duckdb}$ & ${mean_new_planning_duckdb} \pm {stddev_new_planning_duckdb}$ \\\\")

print("\nEXECUTION\n")
for query_id in query_ids:
    mean_old_execution_postgres = round(mean(old_execution_time_postgres[query_id]), 2)
    stddev_old_execution_postgres = round(stddev(old_execution_time_postgres[query_id]), 2)
    mean_old_execution_duckdb = round(mean(old_execution_time_duckdb[query_id]), 2)
    stddev_old_execution_duckdb = round(stddev(old_execution_time_duckdb[query_id]), 2)

    mean_new_execution_postgres = round(mean(new_execution_time_postgres[query_id]), 2)
    stddev_new_execution_postgres = round(stddev(new_execution_time_postgres[query_id]), 2)
    mean_new_execution_duckdb = round(mean(new_execution_time_duckdb[query_id]), 2)
    stddev_new_execution_duckdb = round(stddev(new_execution_time_duckdb[query_id]), 2)

    print(f"${query_id}$ & ${mean_old_execution_postgres} \pm {stddev_old_execution_postgres}$ & ${mean_new_execution_postgres} \pm {stddev_new_execution_postgres}$ & ${mean_old_execution_duckdb} \pm {stddev_old_execution_duckdb}$ & ${mean_new_execution_duckdb} \pm {stddev_new_execution_duckdb}$ \\\\")

print("\nTOTAL\n")
for query_id in query_ids:
    mean_old_total_postgres = round(mean(old_total_time_postgres[query_id]), 2)
    stddev_old_total_postgres = round(stddev(old_total_time_postgres[query_id]), 2)
    mean_old_total_duckdb = round(mean(old_total_time_duckdb[query_id]), 2)
    stddev_old_total_duckdb = round(stddev(old_total_time_duckdb[query_id]), 2)

    mean_new_total_postgres = round(mean(new_total_time_postgres[query_id]), 2)
    stddev_new_total_postgres = round(stddev(new_total_time_postgres[query_id]), 2)
    mean_new_total_duckdb = round(mean(new_total_time_duckdb[query_id]), 2)
    stddev_new_total_duckdb = round(stddev(new_total_time_duckdb[query_id]), 2)

    print(f"${query_id}$ & ${mean_old_total_postgres} \pm {stddev_old_total_postgres}$ & ${mean_new_total_postgres} \pm {stddev_new_total_postgres}$ & ${mean_old_total_duckdb} \pm {stddev_old_total_duckdb}$ & ${mean_new_total_duckdb} \pm {stddev_new_total_duckdb}$ \\\\")
