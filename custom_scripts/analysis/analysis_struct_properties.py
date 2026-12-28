import csv
import statistics
from pathlib import Path

STRUCT_PROPERTIES_FILE_MB = Path("query_templates_neg/mb_cq_neg/structural_properties.csv")
STRUCT_PROPERTIES_FILE_SPJ = Path("query_templates_neg/spj_cq_neg/structural_properties.csv")
MEASUREMENTS_FOR_RUNS = Path("results/postgres/postgres_runs_20261219_151601.csv")


def mean(values):
    return statistics.mean(values) if values else None


def median(values):
    return statistics.median(values) if values else None


def stddev(values):
    return statistics.stdev(values) if len(values) >= 2 else 0.0


nsw_by_id = {}
signed_by_id = {}
beta_by_id = {}

planning_time_by_nsw = {}
execution_time_by_nsw = {}
total_time_by_nsw = {}

planning_time_by_signed = {}
execution_time_by_signed = {}
total_time_by_signed = {}

planning_time_by_beta = {}
execution_time_by_beta = {}
total_time_by_beta = {}

with open(STRUCT_PROPERTIES_FILE_MB, "r") as struct_props_file_mb:
    reader = csv.DictReader(struct_props_file_mb)

    for row in reader:
        if row["kind"] == "summary":
            nsw_by_id[row["query_id"]] = row["nest-set width"]
            signed_by_id[row["query_id"]] = row["signed-acyclic"]
            beta_by_id[row["query_id"]] = row["beta-acyclic"]

with open(STRUCT_PROPERTIES_FILE_SPJ, "r") as struct_props_file_spj:
    reader = csv.DictReader(struct_props_file_spj)

    for row in reader:
        if row["kind"] == "summary":
            nsw_by_id[row["query_id"]] = row["nest-set width"]
            signed_by_id[row["query_id"]] = row["signed-acyclic"]
            beta_by_id[row["query_id"]] = row["beta-acyclic"]

with open(MEASUREMENTS_FOR_RUNS, "r") as measurements_file:
    reader = csv.DictReader(measurements_file)

    for row in reader:
        query_id = row["query_id"]
        planning = float(row["planning_ms"])
        execution = float(row["execution_ms"])
        total = float(row["server_total_ms"])

        if nsw_by_id[query_id] not in planning_time_by_nsw:
            planning_time_by_nsw[nsw_by_id[query_id]] = [planning]
        else:
            planning_time_by_nsw[nsw_by_id[query_id]].append(planning)

        if signed_by_id[query_id] not in planning_time_by_signed:
            planning_time_by_signed[signed_by_id[query_id]] = [planning]
        else:
            planning_time_by_signed[signed_by_id[query_id]].append(planning)

        if beta_by_id[query_id] not in planning_time_by_beta:
            planning_time_by_beta[beta_by_id[query_id]] = [planning]
        else:
            planning_time_by_beta[beta_by_id[query_id]].append(planning)

        if nsw_by_id[query_id] not in execution_time_by_nsw:
            execution_time_by_nsw[nsw_by_id[query_id]] = [execution]
        else:
            execution_time_by_nsw[nsw_by_id[query_id]].append(execution)

        if signed_by_id[query_id] not in execution_time_by_signed:
            execution_time_by_signed[signed_by_id[query_id]] = [execution]
        else:
            execution_time_by_signed[signed_by_id[query_id]].append(execution)

        if beta_by_id[query_id] not in execution_time_by_beta:
            execution_time_by_beta[beta_by_id[query_id]] = [execution]
        else:
            execution_time_by_beta[beta_by_id[query_id]].append(execution)

        if nsw_by_id[query_id] not in total_time_by_nsw:
            total_time_by_nsw[nsw_by_id[query_id]] = [total]
        else:
            total_time_by_nsw[nsw_by_id[query_id]].append(total)

        if signed_by_id[query_id] not in total_time_by_signed:
            total_time_by_signed[signed_by_id[query_id]] = [total]
        else:
            total_time_by_signed[signed_by_id[query_id]].append(total)

        if beta_by_id[query_id] not in total_time_by_beta:
            total_time_by_beta[beta_by_id[query_id]] = [total]
        else:
            total_time_by_beta[beta_by_id[query_id]].append(total)


print("\nNSW\n")
print("\nPLANNING\n")
for nsw in planning_time_by_nsw:
    mean_nsw = mean(planning_time_by_nsw[nsw])
    stddev_nsw = stddev(planning_time_by_nsw[nsw])
    print(f"({nsw}, {mean_nsw}) +- ({stddev_nsw}, {stddev_nsw})")

print("\nEXECUTION\n")
for nsw in execution_time_by_nsw:
    mean_nsw = mean(execution_time_by_nsw[nsw])
    stddev_nsw = stddev(execution_time_by_nsw[nsw])
    print(f"({nsw}, {mean_nsw}) +- ({stddev_nsw}, {stddev_nsw})")

print("\nTOTAL\n")
for nsw in total_time_by_nsw:
    mean_nsw = mean(total_time_by_nsw[nsw])
    stddev_nsw = stddev(total_time_by_nsw[nsw])
    print(f"({nsw}, {mean_nsw}) +- ({stddev_nsw}, {stddev_nsw})")

print("\nSIGNED\n")
for signed in planning_time_by_signed:
    mean_planning = round(mean(planning_time_by_signed[signed]), 2)
    stddev_planning = round(stddev(planning_time_by_signed[signed]), 2)

    mean_execution = round(mean(execution_time_by_signed[signed]), 2)
    stddev_execution = round(stddev(execution_time_by_signed[signed]), 2)

    mean_total = round(mean(total_time_by_signed[signed]), 2)
    stddev_total = round(stddev(total_time_by_signed[signed]), 2)

    print(f"{signed} & ${mean_planning} \pm {stddev_planning}$ & ${mean_execution} \pm {stddev_execution}$ & ${mean_total} \pm {stddev_total}$ \\\\")

print("\nBETA\n")
for beta in planning_time_by_beta:
    mean_planning = round(mean(planning_time_by_beta[beta]), 2)
    stddev_planning = round(stddev(planning_time_by_beta[beta]), 2)

    mean_execution = round(mean(execution_time_by_beta[beta]), 2)
    stddev_execution = round(stddev(execution_time_by_beta[beta]), 2)

    mean_total = round(mean(total_time_by_beta[beta]), 2)
    stddev_total = round(stddev(total_time_by_beta[beta]), 2)

    print(f"{beta} & ${mean_planning} \pm {stddev_planning}$ & ${mean_execution} \pm {stddev_execution}$ & ${mean_total} \pm {stddev_total}$ \\\\")