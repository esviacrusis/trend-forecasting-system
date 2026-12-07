import csv
from pathlib import Path


source_path = Path(
    "files/stage3output_editorial_ground_truth_ss2025_terms_nbs_candidates_20261130.csv"
)
nbs_path = Path("/private/tmp/nbs_color_canonical_267.csv")
output_path = Path(
    "files/editorial_nbs_human_evaluator_review_10_terms_20261130.csv"
)

# Ten representative unresolved terms spanning yellow, pink, blue, orange,
# green, brown, red, and metallic editorial language.
selected_candidates = {
    "butter yellow": [86, 87, 89],
    "powder pink": [4, 7, 28],
    "azure": [176, 177, 181],
    "cerulean": [176, 181, 186],
    "tangerine dream": [48, 50, 66],
    "lichen": [106, 110, 123],
    "mocha mousse": [55, 57, 60],
    "oxblood": [14, 21, 257],
    "mint": [143, 148, 162],
    "24k gold": [66, 67, 83],
}

with source_path.open(newline="", encoding="utf-8") as source_file:
    source_rows = list(csv.DictReader(source_file))

with nbs_path.open(newline="", encoding="utf-8") as nbs_file:
    nbs_rows = {int(row["iscc_nbs_number"]): row for row in csv.DictReader(nbs_file)}

source_by_term = {}
for row in source_rows:
    term = row["normalized_color_term"]
    if term in selected_candidates and term not in source_by_term:
        source_by_term[term] = row

missing_terms = sorted(set(selected_candidates) - set(source_by_term))
if missing_terms:
    raise ValueError(f"Selected terms missing from Stage 3 output: {missing_terms}")

output_fields = [
    "review_id",
    "source_color_text",
    "normalized_color_term",
    "article_title",
    "magazine",
    "publish_date",
    "article_url",
    "source_row_number",
    "recommendation_rationale",
]
for candidate_number in range(1, 4):
    output_fields.extend(
        [
            f"candidate_{candidate_number}_nbs_number",
            f"candidate_{candidate_number}_nbs_name",
            f"candidate_{candidate_number}_hex",
            f"candidate_{candidate_number}_lab_l",
            f"candidate_{candidate_number}_lab_a",
            f"candidate_{candidate_number}_lab_b",
            f"candidate_{candidate_number}_nbs_level1",
            f"candidate_{candidate_number}_nbs_level2",
            f"candidate_{candidate_number}_nbs_level3",
        ]
    )
for evaluator_number in range(1, 5):
    output_fields.extend(
        [
            f"evaluator_{evaluator_number}_selected_nbs_number",
            f"evaluator_{evaluator_number}_decision",
            f"evaluator_{evaluator_number}_notes",
        ]
    )
output_fields.extend(
    [
        "consensus_nbs_number",
        "consensus_status",
        "consensus_notes",
        "review_version",
    ]
)

rationales = {
    "butter yellow": "Fashion yellow; compare light, moderate, and pale yellow candidates.",
    "powder pink": "Soft pale pink; compare light pink, pale pink, and light yellowish pink.",
    "azure": "Bright/light blue editorial term; compare vivid, brilliant, and light blue.",
    "cerulean": "Blue editorial term with possible gray/light interpretation.",
    "tangerine dream": "Orange-yellow fashion term; compare orange and orange-yellow candidates.",
    "lichen": "Muted yellow-green/olive term; compare light, grayish, and olive-green candidates.",
    "mocha mousse": "Brown editorial term; compare strong, light, and light grayish brown.",
    "oxblood": "Very dark red; compare very deep red, blackish red, and very deep purplish red.",
    "mint": "Pale green editorial term; compare very light/pale green and very light bluish green.",
    "24k gold": "Metallic yellow-orange term; compare orange-yellow and brilliant yellow candidates.",
}

rows = []
for review_id, term in enumerate(selected_candidates, start=1):
    source = source_by_term[term]
    row = {
        "review_id": f"ED-NBS-{review_id:03d}",
        "source_color_text": source["source_color_text"],
        "normalized_color_term": term,
        "article_title": source["Article Title"],
        "magazine": source["Magazine"],
        "publish_date": source["Publish Date"],
        "article_url": source["URL"],
        "source_row_number": source["source_row_number"],
        "recommendation_rationale": rationales[term],
        "consensus_nbs_number": "",
        "consensus_status": "pending_4_evaluator_review",
        "consensus_notes": "",
        "review_version": "editorial-nbs-review-20261130",
    }
    for candidate_number, nbs_number in enumerate(selected_candidates[term], start=1):
        candidate = nbs_rows[nbs_number]
        prefix = f"candidate_{candidate_number}_"
        row[prefix + "nbs_number"] = candidate["iscc_nbs_number"]
        row[prefix + "nbs_name"] = candidate["canonical_name"]
        row[prefix + "hex"] = candidate["hex_reference"]
        row[prefix + "lab_l"] = candidate["lab_l"]
        row[prefix + "lab_a"] = candidate["lab_a"]
        row[prefix + "lab_b"] = candidate["lab_b"]
        row[prefix + "nbs_level1"] = candidate["iscc_nbs_level1"]
        row[prefix + "nbs_level2"] = candidate["iscc_nbs_level2"]
        row[prefix + "nbs_level3"] = candidate["iscc_nbs_level3"]
    for evaluator_number in range(1, 5):
        row[f"evaluator_{evaluator_number}_selected_nbs_number"] = ""
        row[f"evaluator_{evaluator_number}_decision"] = ""
        row[f"evaluator_{evaluator_number}_notes"] = ""
    rows.append(row)

with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"review_terms={len(rows)}")
print("evaluators_per_term=4")
print("candidate_nbs_options_per_term=3")
print(f"output={output_path}")
