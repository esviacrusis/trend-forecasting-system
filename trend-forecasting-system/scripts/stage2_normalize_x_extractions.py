import csv
from datetime import datetime

source_path = "/Users/eric/Downloads/X_Images_Color_Ext_prominence_20261123_iscc_nbs.csv"
output_path = "files/stage2output_x_extractions_normalized_20261130.csv"

integer_fields = {"media_index", "image_width", "image_height", "color_rank", "mask_component_count"}
decimal_fields = {
    "garment_coverage", "garment_confidence", "centroid_l", "centroid_a", "centroid_b",
    "proportion", "prominence_score", "delta_e", "interior_coverage",
    "lighting_adjustment_strength", "cool_pixel_share", "warm_pixel_share",
    "apparel_score", "color_confidence", "iscc_nbs_delta_e_2000",
}
boolean_fields = {"review_required", "hue_aware_correction_applied", "hue_consistency_flag"}

def clean_timestamp(value):
    value = value.strip()
    if not value:
        return ""
    return datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()

def clean_numeric(value, integer=False):
    value = value.strip()
    if not value:
        return ""
    try:
        return str(int(float(value))) if integer else f"{float(value):.6f}".rstrip("0").rstrip(".")
    except ValueError:
        return value

def clean_boolean(value):
    value = value.strip().lower()
    if value in {"true", "1", "yes", "y"}:
        return "true"
    if value in {"false", "0", "no", "n"}:
        return "false"
    return value

with open(source_path, newline="") as source_file:
    reader = csv.DictReader(source_file)
    rows = list(reader)
    source_fields = [field.lstrip("\ufeff") for field in reader.fieldnames or []]

for index, original_row in enumerate(rows):
    row = original_row
    if "\ufeffrun_id" in row:
        row["run_id"] = row.pop("\ufeffrun_id")
    row = {key.lstrip("\ufeff"): (value.strip() if isinstance(value, str) else value) for key, value in row.items()}
    row["platform"] = row.get("platform", "").lower()
    row["platform_label"] = row.get("platform_label", "").strip()
    row["created_at"] = clean_timestamp(row.get("created_at", ""))
    row["created_at_source"] = clean_timestamp(row.get("created_at_source", ""))
    for field in integer_fields:
        row[field] = clean_numeric(row.get(field, ""), integer=True)
    for field in decimal_fields:
        row[field] = clean_numeric(row.get(field, ""))
    for field in boolean_fields:
        row[field] = clean_boolean(row.get(field, ""))
    row["source_color_id"] = row.get("color_id", "")
    row["post_url"] = row.get("tweet_url", "")
    row["account_handle"] = row.get("author_username", "")
    row["post_image_key"] = f"{row.get('post_id', '')}|{row.get('image_key', '')}"
    row["color_observation_key"] = f"{row.get('post_id', '')}|{row.get('image_key', '')}|{row.get('color_rank', '')}"
    row["normalization_status"] = "normalized"
    rows[index] = row

output_fields = [field for field in source_fields if field in rows[0]]
for field in ["source_color_id", "post_url", "account_handle", "post_image_key", "color_observation_key", "normalization_status"]:
    if field not in output_fields:
        output_fields.append(field)

with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"source_rows={len(rows)} output_rows={len(rows)} output_columns={len(output_fields)} output={output_path}")
