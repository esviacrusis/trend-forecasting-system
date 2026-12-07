import csv
import re
import unicodedata
from pathlib import Path


source_path = Path(
    "files/stage1output_editorial_ground_truth_ss2025_revised_workbook_20261130.csv"
)
output_path = Path(
    "files/stage2output_editorial_ground_truth_ss2025_terms_normalized_20261130.csv"
)


def normalize_term(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = "".join(character for character in value if not unicodedata.combining(character))
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[-_/]+", " ", value)
    value = re.sub(r"[^a-z0-9 ]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def split_color_expression(expression: str):
    terms = []
    for comma_part in expression.split(","):
        comma_part = comma_part.strip()
        if not comma_part:
            continue

        parenthetical = re.match(r"^(.*?)\(([^()]*)\)\s*$", comma_part)
        if parenthetical:
            base = parenthetical.group(1).strip()
            alias = parenthetical.group(2).strip()
            if base:
                terms.append((base, "comma_parenthetical_base"))
            if alias:
                terms.append((alias, "comma_parenthetical_alias"))
            continue

        slash_plus_parts = re.split(r"\s*(?:/|\+)\s*", comma_part)
        if len(slash_plus_parts) > 1:
            for part in slash_plus_parts:
                if part.strip():
                    terms.append((part.strip(), "comma_slash_plus"))
        else:
            terms.append((comma_part, "comma"))
    return terms


with source_path.open(newline="", encoding="utf-8") as source_file:
    source_rows = list(csv.DictReader(source_file))

if len(source_rows) != 6:
    raise ValueError(f"Expected 6 Stage 1 rows; found {len(source_rows)}")

output_rows = []
for row in source_rows:
    split_terms = split_color_expression(row["Trending Colours Named"])
    for term_sequence, (source_color_text, split_method) in enumerate(split_terms, start=1):
        output_row = dict(row)
        output_row["source_color_text"] = source_color_text
        output_row["normalized_color_term"] = normalize_term(source_color_text)
        output_row["term_sequence"] = str(term_sequence)
        output_row["split_method"] = split_method
        output_row["staging_stage"] = "stage_2"
        output_row["staging_status"] = "ss2025_term_normalized"
        output_rows.append(output_row)

output_fields = list(source_rows[0].keys()) + [
    "source_color_text",
    "normalized_color_term",
    "term_sequence",
    "split_method",
]

output_path.parent.mkdir(parents=True, exist_ok=True)
with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"source_rows={len(source_rows)}")
print(f"normalized_term_rows={len(output_rows)}")
print(f"unique_normalized_terms={len({row['normalized_color_term'] for row in output_rows})}")
print(f"output={output_path}")
