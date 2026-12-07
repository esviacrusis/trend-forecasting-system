import csv
from collections import Counter
from pathlib import Path


stage3_path = Path(
    "files/stage3output_editorial_ground_truth_ss2025_terms_nbs_validated_20261130.csv"
)
nbs_path = Path("/private/tmp/nbs_color_canonical_267.csv")
output_path = Path(
    "files/editorial_nbs_human_evaluator_review_all_36_terms_20261130.csv"
)

# Candidate sets are deliberately recommendations for evaluator review, not
# automatic mappings. IDs refer to the project's 267-color NBS reference.
candidate_ids = {
    "sunbeam": [83, 86, 89],
    "butter yellow": [89, 86, 87],
    "powder pink": [7, 4, 28],
    "azure": [177, 176, 181],
    "cerulean": [181, 177, 186],
    "tangerine dream": [68, 50, 66],
    "lichen": [122, 106, 110],
    "caffe mocha": [60, 57, 55],
    "mocha mousse": [60, 57, 55],
    "lemongrass": [119, 115, 122],
    "winterberry": [13, 21, 257],
    "lemony yellow": [82, 86, 89],
    "bittersweet orange": [36, 48, 66],
    "saffron": [71, 70, 72],
    "vermillion": [34, 35, 36],
    "banana yellow": [86, 87, 89],
    "cantaloupe": [73, 70, 66],
    "mint": [143, 148, 162],
    "oxblood": [14, 257, 21],
    "taupe": [60, 63, 64],
    "white": [263, 92, 153],
    "coffee tones": [55, 57, 60],
    "red velvet": [13, 14, 21],
    "deep brown": [56, 60, 55],
    "kermit green": [141, 146, 123],
    "sky blue": [177, 181, 185],
    "shimmering silver": [265, 264, 266],
    "fiery red": [11, 12, 13],
    "24k gold": [83, 67, 66],
    "tea rose": [28, 31, 7],
    "icy blue": [180, 184, 189],
    "marigold": [69, 70, 82],
    "cardinal red": [11, 15, 254],
    "periwinkle": [198, 202, 203],
    "chocolate brown": [55, 59, 75],
    "frog green": [139, 141, 145],
}

with stage3_path.open(newline="", encoding="utf-8") as source_file:
    stage3_rows = list(csv.DictReader(source_file))
with nbs_path.open(newline="", encoding="utf-8") as nbs_file:
    nbs_rows = {int(row["iscc_nbs_number"]): row for row in csv.DictReader(nbs_file)}

by_term = {}
counts = Counter()
for row in stage3_rows:
    term = row["normalized_color_term"]
    counts[term] += 1
    by_term.setdefault(term, row)

missing = sorted(set(by_term) - set(candidate_ids))
if missing:
    raise ValueError(f"No candidate set defined for: {missing}")
if len(by_term) != 36:
    raise ValueError(f"Expected 36 unique terms; found {len(by_term)}")

fields = [
    "review_id",
    "source_color_text",
    "normalized_color_term",
    "occurrence_count",
    "article_title",
    "magazine",
    "publish_date",
    "article_url",
    "source_row_number",
    "current_stage3_status",
    "current_stage3_nbs_number",
    "current_stage3_nbs_name",
    "existing_validation_status",
    "existing_source_validation_url",
    "existing_pantone_url",
]
for n in range(1, 4):
    fields.extend(
        [
            f"candidate_{n}_nbs_number",
            f"candidate_{n}_nbs_name",
            f"candidate_{n}_hex",
            f"candidate_{n}_lab_l",
            f"candidate_{n}_lab_a",
            f"candidate_{n}_lab_b",
            f"candidate_{n}_nbs_level1",
            f"candidate_{n}_nbs_level2",
            f"candidate_{n}_nbs_level3",
        ]
    )
for n in range(1, 5):
    fields.extend(
        [
            f"evaluator_{n}_selected_nbs_number",
            f"evaluator_{n}_decision",
            f"evaluator_{n}_notes",
        ]
    )
fields.extend(["consensus_nbs_number", "consensus_status", "consensus_notes", "review_version"])

rows = []
for review_id, term in enumerate(sorted(by_term), start=1):
    source = by_term[term]
    row = {
        "review_id": f"ED-NBS-{review_id:03d}",
        "source_color_text": source["source_color_text"],
        "normalized_color_term": term,
        "occurrence_count": str(counts[term]),
        "article_title": source["Article Title"],
        "magazine": source["Magazine"],
        "publish_date": source["Publish Date"],
        "article_url": source["URL"],
        "source_row_number": source["source_row_number"],
        "current_stage3_status": source["nbs_mapping_status"],
        "current_stage3_nbs_number": source["iscc_nbs_number"],
        "current_stage3_nbs_name": source["iscc_nbs_level3"],
        "existing_validation_status": source["validation_status"],
        "existing_source_validation_url": source["source_validation_url"],
        "existing_pantone_url": source["pantone_url"],
        "consensus_nbs_number": "",
        "consensus_status": "pending_4_evaluator_review",
        "consensus_notes": "",
        "review_version": "editorial-nbs-review-all-36-20261130",
    }
    for n, nbs_number in enumerate(candidate_ids[term], start=1):
        candidate = nbs_rows[nbs_number]
        prefix = f"candidate_{n}_"
        row[prefix + "nbs_number"] = candidate["iscc_nbs_number"]
        row[prefix + "nbs_name"] = candidate["canonical_name"]
        row[prefix + "hex"] = candidate["hex_reference"]
        row[prefix + "lab_l"] = candidate["lab_l"]
        row[prefix + "lab_a"] = candidate["lab_a"]
        row[prefix + "lab_b"] = candidate["lab_b"]
        row[prefix + "nbs_level1"] = candidate["iscc_nbs_level1"]
        row[prefix + "nbs_level2"] = candidate["iscc_nbs_level2"]
        row[prefix + "nbs_level3"] = candidate["iscc_nbs_level3"]
    for n in range(1, 5):
        row[f"evaluator_{n}_selected_nbs_number"] = ""
        row[f"evaluator_{n}_decision"] = ""
        row[f"evaluator_{n}_notes"] = ""
    rows.append(row)

with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"unique_terms={len(rows)}")
print(f"total_source_occurrences={sum(counts.values())}")
print("candidate_options_per_term=3")
print("evaluators_per_term=4")
print(f"output={output_path}")
