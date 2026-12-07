import csv

source_path = "files/stage2output_instagram_extractions_normalized_20261130.csv"
current_ids_path = "/private/tmp/current_instagram_social_post_ids.tsv"
output_path = "files/stage3output_instagram_extractions_post_resolution_20261130.csv"

with open(current_ids_path) as ids_file:
    current_post_ids = {line.strip() for line in ids_file if line.strip()}

with open(source_path, newline="") as source_file:
    reader = csv.DictReader(source_file)
    rows = list(reader)
    fieldnames = list(reader.fieldnames or [])

new_fields = [
    "social_post_id",
    "platform_id_candidate",
    "platform_mapping_status",
    "post_mapping_status",
    "post_mapping_method",
    "post_mapping_note",
]
for field in new_fields:
    if field not in fieldnames:
        fieldnames.append(field)

matched_rows = 0
pending_rows = 0
for row in rows:
    post_id = row.get("post_id", "").strip()
    if post_id in current_post_ids:
        row["social_post_id"] = post_id
        row["post_mapping_status"] = "matched_current_social_posts"
        row["post_mapping_method"] = "exact_post_id"
        row["post_mapping_note"] = "Exact ID exists in current Instagram social_posts; verify official batch provenance."
        matched_rows += 1
    else:
        row["social_post_id"] = ""
        row["post_mapping_status"] = "pending_official_social_posts"
        row["post_mapping_method"] = "not_yet_loaded"
        row["post_mapping_note"] = "Current social_posts does not contain this ID; expected to resolve after official Instagram post ingestion."
        pending_rows += 1
    row["platform_id_candidate"] = "2"
    row["platform_mapping_status"] = "resolved"

with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"source_rows={len(rows)} matched_current_rows={matched_rows} pending_rows={pending_rows} unique_source_posts={len({r.get('post_id','') for r in rows})} output={output_path}")
