import csv
from collections import Counter
from datetime import datetime

source_path = "/Users/eric/Downloads/Instagram_Images_Color_Ext_prominence_20261123_iscc_nbs (1).csv"
output_path = "files/stage1output_instagram_extractions_profile_20261130.csv"

with open(source_path, newline="") as source_file:
    reader = csv.DictReader(source_file)
    rows = list(reader)
    fields = reader.fieldnames or []

def values(field):
    return [row.get(field, "").strip() for row in rows]

def nonblank(field):
    return sum(bool(value) for value in values(field))

def unique_count(field):
    return len({value for value in values(field) if value})

def duplicate_count(key_fields):
    counts = Counter(tuple(row.get(field, "").strip() for field in key_fields) for row in rows)
    return sum(count - 1 for count in counts.values() if count > 1)

def add(check, metric, value, status, notes=""):
    report.append({
        "check_name": check,
        "metric": metric,
        "value": value,
        "status": status,
        "notes": notes,
    })

report = []
add("row_count", "source_rows", len(rows), "PASS")
add("unique_posts", "unique_post_id", unique_count("post_id"), "INFO", "Post-level parent key candidate")
add("unique_images", "unique_image_key", unique_count("image_key"), "INFO", "Image-level extraction key candidate")
add("unique_post_images", "post_id_plus_image_key", len({(r.get("post_id", "").strip(), r.get("image_key", "").strip()) for r in rows}), "INFO")
add("unique_source_colors", "unique_color_id", unique_count("color_id"), "INFO")
add("duplicate_post_image_color_rank", "duplicate_rows", duplicate_count(["post_id", "image_key", "color_rank"]), "INFO", "Expected when repeated observations exist; review before aggregation")
add("platform_values", "platform", "|".join(sorted({v for v in values("platform") if v})), "PASS" if {v.lower() for v in values("platform") if v} == {"instagram"} else "REVIEW")
add("source_run_values", "run_id", "|".join(sorted({v for v in values("run_id") if v})), "INFO", "Source label; not necessarily a database runs.run_id UUID")
add("created_at_range", "created_at", f"{min(values('created_at'))} to {max(values('created_at'))}", "PASS" if all(values("created_at")) else "REVIEW")
add("nbs_mapping_status", "status_counts", "|".join(f"{k or '<blank>'}:{v}" for k, v in sorted(Counter(values("iscc_nbs_mapping_status")).items())), "INFO")
add("nbs_shade_name", "nonblank_rows", nonblank("iscc_nbs_shade_name"), "PASS" if nonblank("iscc_nbs_shade_name") == len(rows) else "REVIEW")
add("post_id", "nonblank_rows", nonblank("post_id"), "PASS" if nonblank("post_id") == len(rows) else "FAIL")
add("image_key", "nonblank_rows", nonblank("image_key"), "PASS" if nonblank("image_key") == len(rows) else "FAIL")
add("created_at", "nonblank_rows", nonblank("created_at"), "PASS" if nonblank("created_at") == len(rows) else "FAIL")
add("post_url", "nonblank_rows", nonblank("post_url"), "PASS" if nonblank("post_url") == len(rows) else "REVIEW")
add("image_url", "nonblank_rows", nonblank("image_url"), "PASS" if nonblank("image_url") == len(rows) else "REVIEW")
add("prominence_score", "nonblank_rows", nonblank("prominence_score"), "PASS" if nonblank("prominence_score") == len(rows) else "REVIEW")
add("color_confidence", "nonblank_rows", nonblank("color_confidence"), "PASS" if nonblank("color_confidence") == len(rows) else "REVIEW")
add("field_count", "source_columns", len(fields), "INFO", "BOM-normalized run_id detected by CSV parser")
add("destination_grain", "recommended", "one row per post_id + image_key + extraction run; aggregate color rows", "REVIEW", "Current social_post_extractions primary key is post_id + extracted_at")

with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=["check_name", "metric", "value", "status", "notes"])
    writer.writeheader()
    writer.writerows(report)

print(f"source_rows={len(rows)} source_columns={len(fields)} report_rows={len(report)} output={output_path}")
