import collections
import csv
import os

source_path = "/private/tmp/runway_presence_nbs_aligned.csv"
output_path = "files/stage5output_runway_color_presence_nbs_only_deduplicated_20261130.csv"
fields = [
    "presence_id", "show_id", "look_id", "color_id", "source_level",
    "prominence_score", "occurrences", "run_id", "iscc_nbs_number",
]

groups = collections.defaultdict(list)
with open(source_path, newline="") as source_file:
    for row in csv.DictReader(source_file):
        key = (row["show_id"], row["look_id"], row["color_id"], row["run_id"], row["iscc_nbs_number"])
        groups[key].append(row)

os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=fields)
    writer.writeheader()
    for key, rows in groups.items():
        writer.writerow({
            "presence_id": min(row["presence_id"] for row in rows),
            "show_id": key[0],
            "look_id": key[1],
            "color_id": key[2],
            "source_level": max(row["source_level"] for row in rows),
            "prominence_score": f"{max(float(row['prominence_score']) for row in rows):.6f}",
            "occurrences": sum(int(row["occurrences"]) for row in rows),
            "run_id": key[3],
            "iscc_nbs_number": key[4],
        })

print(f"source_rows=11434 output_rows={len(groups)} duplicate_rows_collapsed={11434-len(groups)} output={output_path}")
