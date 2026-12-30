
import csv
import statistics
from pathlib import Path
from collections import defaultdict

STRUCT_PROPERTIES_FILES = [
    Path("query_templates_neg/mb_cq_neg/structural_properties.csv"),
    Path("query_templates_neg/spj_cq_neg/structural_properties.csv"),
]

MEASUREMENTS_FILE = Path(
    "results/duckdb/duckdb_runs_20261210_114126.csv"
)

EXPECTED_RUNS = 3


def median(values):
    return statistics.median(values) if values else None


def quartiles(values):
    if not values:
        return None, None, None

    if len(values) == 1:
        return values[0], values[0], values[0]

    quartile_values = statistics.quantiles(
        values,
        n=4,
        method="inclusive"
    )

    return quartile_values[0], median(values), quartile_values[2]


def load_structural_properties(paths):
    properties = {}

    for path in paths:
        with open(path, newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                if row["kind"] != "summary":
                    continue

                query_id = row["query_id"]

                classification = {
                    "nsw": int(row["nest-set width"]),
                    "signed": row["signed-acyclic"].strip().lower() == "true",
                    "beta": row["beta-acyclic"].strip().lower() == "true",
                }

                if query_id in properties:
                    if properties[query_id] != classification:
                        raise ValueError(
                            f"Conflicting structural classifications for {query_id}"
                        )
                    raise ValueError(
                        f"Duplicate structural classification for {query_id}"
                    )

                properties[query_id] = classification

    return properties


def load_measurements(path):
    measurements = defaultdict(list)

    with open(path, newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            query_id = row["query_id"]

            measurements[query_id].append({
                "planning": float(row["planning_ms"]),
                "execution": float(row["execution_ms"]),
            })

    return measurements


properties = load_structural_properties(STRUCT_PROPERTIES_FILES)
measurements = load_measurements(MEASUREMENTS_FILE)

# Check that both files cover exactly the same query IDs.
if set(properties) != set(measurements):
    missing_properties = set(measurements) - set(properties)
    missing_measurements = set(properties) - set(measurements)

    raise ValueError(
        f"Missing structural properties: {sorted(missing_properties)}\n"
        f"Missing measurements: {sorted(missing_measurements)}"
    )

# Calculate one mean per query across its repeated executions.
query_results = {}

for query_id, runs in measurements.items():
    if len(runs) != EXPECTED_RUNS:
        raise ValueError(
            f"Query {query_id} has {len(runs)} runs; "
            f"expected {EXPECTED_RUNS}"
        )

    query_results[query_id] = {
        "planning": statistics.mean(
            [run["planning"] for run in runs]
        ),
        "execution": statistics.mean(
            [run["execution"] for run in runs]
        ),
        **properties[query_id],
    }


def group_results(property_name):
    groups = defaultdict(lambda: {
        "planning": [],
        "execution": [],
    })

    for result in query_results.values():
        group = result[property_name]

        groups[group]["planning"].append(result["planning"])
        groups[group]["execution"].append(result["execution"])

    return groups


def print_nsw():
    print("\nNSW\n")

    groups = group_results("nsw")

    for metric in ("planning", "execution"):
        print(f"\n{metric.upper()}\n")
        print("\\addplot+ coordinates {")

        for nsw in sorted(groups):
            values = groups[nsw][metric]

            q1, med, q3 = quartiles(values)

            lower_error = med - q1
            upper_error = q3 - med

            print(
                f"    ({nsw}, {med:.6f}) "
                f"+= (0, {upper_error:.6f}) "
                f"-= (0, {lower_error:.6f})"
            )

        print("};")


def print_boolean_property(title, property_name):
    print(f"\n{title}\n")

    groups = group_results(property_name)

    for value in sorted(groups):
        planning = groups[value]["planning"]
        execution = groups[value]["execution"]

        q1_planning, med_planning, q3_planning = quartiles(planning)
        q1_execution, med_execution, q3_execution = quartiles(execution)

        lower_planning = med_planning - q1_planning
        upper_planning = q3_planning - med_planning

        lower_execution = med_execution - q1_execution
        upper_execution = q3_execution - med_execution

        print(
            f"{str(value).lower()} & "
            f"${med_planning:.2f}"
            f"_{{-{lower_planning:.2f}}}"
            f"^{{+{upper_planning:.2f}}}$ & "
            f"${med_execution:.2f}"
            f"_{{-{lower_execution:.2f}}}"
            f"^{{+{upper_execution:.2f}}}$ \\\\"
        )


print_nsw()
print_boolean_property("SIGNED", "signed")
print_boolean_property("BETA", "beta")
