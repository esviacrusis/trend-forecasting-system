"""Stage 3: apply the provisional retail presence adoption policy."""

from __future__ import annotations

import csv
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "files/stage2output_retail_adoption_aggregated_20261202.csv"
RECON = BASE / "files/stage2output_retail_adoption_source_reconciliation_20261202.csv"
OUTPUT = BASE / "files/stage3output_retail_adoption_labeled_20261202.csv"
RECON_OUTPUT = BASE / "files/stage3output_retail_adoption_label_reconciliation_20261202.csv"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    with RECON.open(newline="", encoding="utf-8-sig") as handle:
        reconciliation = list(csv.DictReader(handle))

    fields = list(rows[0].keys()) + [
        "retail_adoption_label", "retail_label_method", "retail_label_status",
        "retail_label_reason",
    ]
    labeled = []
    for row in rows:
        observed = int(row["retail_observation_count"] or 0) > 0
        retailers = int(row["retail_retailer_count"] or 0) > 0
        nbs_valid = row["nbs_mapping_status"].startswith("validated_")
        in_scope = row["outcome_window_start"] == "2025-01-01" and row["outcome_window_end"] == "2025-07-31"
        if observed and retailers and nbs_valid and in_scope:
            label = "1"
            status = "provisional_positive_presence"
            reason = "validated NBS color observed in-window across at least one retailer"
        else:
            label = ""
            status = "insufficient_or_unresolved"
            reason = "coverage rule not satisfied"
        out = dict(row)
        out.update({
            "retail_adoption_label": label,
            "retail_label_method": "validated_in_window_presence_v1",
            "retail_label_status": status,
            "retail_label_reason": reason,
        })
        labeled.append(out)

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(labeled)

    recon_fields = list(reconciliation[0].keys()) + ["stage3_population_decision", "stage3_decision_note"]
    recon_out = []
    for row in reconciliation:
        out = dict(row)
        if row["color_id"] in {r["color_id"] for r in rows}:
            out["stage3_population_decision"] = "stage4_publish_authoritative"
            out["stage3_decision_note"] = "Stage 4 validated publish aggregate used for provisional label; Stage 3 row-level file retained for audit."
        else:
            out["stage3_population_decision"] = "audit_only"
            out["stage3_decision_note"] = "Not present in current Stage 2 publish aggregate; not labeled."
        recon_out.append(out)
    with RECON_OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=recon_fields)
        writer.writeheader()
        writer.writerows(recon_out)

    print(f"INPUT_ROWS {len(rows)}")
    print(f"POSITIVE_LABELS {sum(r['retail_adoption_label'] == '1' for r in labeled)}")
    print(f"UNLABELED_ROWS {sum(not r['retail_adoption_label'] for r in labeled)}")
    print(f"SCORES_COMPUTED {sum(bool(r['retail_adoption_score']) for r in labeled)}")
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {RECON_OUTPUT}")


if __name__ == "__main__":
    main()
