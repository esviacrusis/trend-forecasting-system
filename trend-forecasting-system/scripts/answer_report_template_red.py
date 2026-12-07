from __future__ import annotations

import copy
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
ET.register_namespace("w", NS)
W = lambda name: f"{{{NS}}}{name}"

INPUT = Path("/Users/eric/Downloads/Report_Template_Eric_AI_Analytics (1).docx")
OUTPUT = Path("files/Report_Template_Eric_AI_Analytics_answered_red_20261204.docx")


ANSWERS = {
    1: [
        "The team developed a color-trend forecasting system for Spring/Summer fashion. The system combined runway image observations, social-media observations, and Google Trends observations into one color-level feature record. The research question was whether early runway and platform signals could identify colors that later received editorial attention or retail adoption.",
        "The system used a color-season-year grain and an ISCC-NBS color backbone. The implemented SS2025 MVP used the 2024 pre-forecast window and evaluated 80 Spring 2025 runway color contexts. The documented proxy run classified 24 contexts as high-impact candidates and 56 below the threshold. This result was a ranking baseline, not evidence of confirmed commercial success.",
        "The report first describes the data and architecture, then the NLP and color-standardization methods, feature engineering, model strategy, and results. Editorial ground truth and retail adoption were treated as post-cutoff outcomes. Retail catalog presence measured adoption presence, not demand intensity or sales volume. Claims requiring transaction-level retail sales were therefore excluded."
    ],
    2: [
        "Fu and Fisher (2023) provided a useful precedent for combining fashion signals with color normalization and perceptual color matching. Their work used social text terms, standardized color coordinates, CIELAB/LCH distance, and expert validation to reconcile descriptive terms with retailer palettes [1]. The team differed in its target and data constraints: it used a shared ISCC-NBS color dimension and post-forecast editorial and retail validation rather than proprietary transaction sales.",
        "The system also drew on work in color-difference measurement, especially CIEDE2000, for perceptual comparison [2], and on SHAP for model explanation [3]. Social observations were supplied by Instagram and Twitter/X records, while Google Trends supplied search-time-series signals. NLP was used to retain text and color observations, but the SS2025 run did not establish a validated precision estimate for every extraction stage.",
        "The resulting contribution was an auditable data-engineering pipeline: source observations were normalized, linked to the same canonical NBS color identifiers, aggregated into engineered features, and separated from post-cutoff outcome labels. The system therefore supported reproducible experimentation while explicitly recording where data coverage was insufficient."
    ],
    3: [
        "The modeled grain was (color_id, season, year). The documented SS2025 engineered-feature run contained 80 Spring 2025 color-season contexts. The available proxy label marked the top 30 percent of composite scores as high-impact, producing 24 positive proxy rows and 56 lower-ranked rows. Editorial and retail outcome labels were not inputs to that proxy run.",
        "Runway features included runway_looks_with_color and runway_prominence_score. Platform features included Twitter/X weighted engagement, Instagram weighted engagement, cross-platform coverage, average velocity, average persistence, total mentions, active days, and sentiment in the feature JSON. Google Trends features included average index, acceleration, and time to peak. Editorial fields remained null in the original builder, and retail fields were not included in that builder.",
        "The approved SS2025 pre-forecast feature window was 2024-08-01 through 2024-11-30. A true train/dev/test seasonal split was not available for the one-season run. Consequently, percentages describe the proxy ranking only; they do not represent out-of-sample accuracy."
    ],
    4: [
        "The pipeline began with Vogue runway observations, social_posts and social_post_extractions, and Google Trends time series. Each source was staged, checked for identifiers and date windows, and aligned to the ISCC-NBS canonical color dimension. Aggregation produced platform_color_signal and trends_signal, and build_engineered_features.py joined runway, platform, and Trends signals at color-season-year grain.",
        "The model workflow read engineered_features, created a proxy score for the MVP comparison, and produced model-oriented outputs and dashboard data. Editorial ground truth and retail adoption were designed as post-cutoff validation outcomes rather than pre-forecast X inputs. Database ingestion, run UUIDs, and source lineage were tracked separately. Components that lacked complete holdout data or approved outcomes remained provisional."
    ],
    5: [
        "The social pipeline retained post text and image-related extraction records. It normalized source identifiers, dates, platform labels, and extracted color observations. The project used a canonical color dimension rather than allowing each platform to keep an independent color vocabulary.",
        "A validated relevance-precision figure was not available in the documented SS2025 run, and no unsupported precision number was reported. Sentiment and engagement fields were used only where present in the ingested records. The exact lexicon version for the earlier social-text implementation remained a documentation item to confirm; the authoritative color standard for the SS2025 training dataset was the 267-color ISCC-NBS system."
    ],
    6: [
        "Color descriptions from image extraction, social text, editorial articles, and retail catalog records were treated as source observations. The authoritative mapping path was iscc_nbs_number to color_canonical.color_id. Source names such as fashion terms were not placed directly into color_id. The color_canonical table represented the 267 ISCC-NBS records, with NBS-SP-440 as the reference version.",
        "Exact or validated NBS mappings were retained. Ambiguous or unresolved mappings were not forced into a canonical shade and remained review or null candidates. This policy prevented a source synonym from creating a false canonical identity. In the SS2026 Vogue staging example, 4,227 source rows resolved to 4,052 database natural-key rows after 172 duplicate-key groups were aggregated; that staging result was not part of the SS2025 proxy model result."
    ],
    7: [
        "For each color-season-year row, the builder aggregated runway prominence and look counts, retrieved platform metrics for the approved feature window, retrieved Google Trends metrics for the same window, and classified an adoption curve from velocity, persistence, active days, and mentions. The proxy score combined percentile ranks of runway prominence, runway look count, cross-platform coverage, social engagement, velocity, persistence, Trends average index, and Trends acceleration.",
        "The SS2025 test window was explicitly fixed at 2024-08-01 through 2024-11-30. The forecast cutoff was the end of that window. Editorial and retail observations were post-cutoff outcomes and were not placed into the pre-forecast X vector. The main controls were explicit dates, run UUIDs, season/year filters, canonical color IDs, and feature-run lineage."
    ],
    8: [
        "The planned outcome target was a binary high-impact/adoption label: editorial_label represented complete review of the approved editorial article universe, while retail_adoption_label represented qualifying presence across the approved retailer and outcome window. A positive label required confirmed presence; a negative label required complete coverage. Unresolved NBS mappings or incomplete coverage remained null rather than being fabricated as zero.",
        "The documented SS2025 run used an interim top-30-percent proxy label, not an approved outcome label. The training code supported logistic regression and random forest pipelines with median imputation; the random forest used 300 estimators, max_depth 6, min_samples_leaf 2, balanced class weights, and random_state 42. The one-season proxy run did not provide a true holdout, time-based validation, F1, ROC-AUC, PR-AUC, or confusion matrix. SHAP analysis was therefore not treated as a validated model result."
    ],
    9: [
        "The insight layer converted feature and prediction outputs into structured cards containing the color identity, season context, signal values, and explanatory text. Trigger rules were intended to distinguish strong runway evidence, social confirmation, search confirmation, and insufficient coverage. The dashboard read persisted feature and prediction outputs rather than recomputing source observations in the user interface.",
        "Cards were treated as explanatory outputs, not additional labels. Any generated language required checking against the underlying row values, run ID, season, and source coverage. Because the documented SS2025 result was a proxy baseline, insight cards were provisional unless tied to a frozen and validated outcome run."
    ],
    10: [
        "The SS2025 proxy comparison was associated with engineered-feature run bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7 and used the approved 2024-08-01 through 2024-11-30 feature window. The source tables, canonical color reference, feature-window parameters, and run UUID were recorded as lineage metadata.",
        "A production freeze would additionally require a final outcome snapshot, approved label-policy version, complete source coverage, and a reproducible model artifact. Those conditions were not all satisfied by the one-season proxy run, so the result remained an MVP baseline."
    ],
    11: [
        "The headline SS2025 result was 80 runway color contexts evaluated, with 24 classified as high-impact candidates and 56 below the top-30-percent proxy threshold. Black, NBS #267, ranked highest in the documented comparison. Brownish pink (#33), medium gray (#265), light gray (#264), and yellowish gray (#93) were also among the higher-ranked candidates.",
        "These values described the proxy ranking, not supervised predictive accuracy. The run had no approved editorial or retail Y label in the model input, no true holdout, only three rows with Google Trends coverage, and no reported F1, ROC-AUC, PR-AUC, or confusion matrix. Ablation and SHAP conclusions were therefore not reported as validated findings.",
        "The main weakness was target construction: the proxy score was derived from the same engineered signals used to rank the colors. The run demonstrated a reproducible ranking workflow, but it did not demonstrate that the signals predicted later adoption."
    ],
    12: [
        "No validated frozen insight-card examples were included in the documented SS2025 proxy run. The ranked colors reported in section 5.4-E were model-comparison outputs, not approved production cards. This section remained provisional until a frozen outcome run produced cards linked to a run UUID and verified source coverage."
    ],
    13: [
        "The team completed an SS2025 MVP ranking pipeline that combined runway, social, and search signals. The strongest result was a reproducible 24-of-80 high-impact proxy ranking, but the principal limitation was the absence of a true outcome-based holdout and the sparse Google Trends coverage. The next step was to train and evaluate against approved editorial and retail adoption labels, using complete coverage rules and time-based validation.",
        "Future work included multi-season training, explicit train/dev/test splits, complete editorial article review, complete retailer/date coverage, calibrated color mapping, stronger social and Trends coverage, F1/ROC-AUC/PR-AUC reporting, confusion matrices, ablation tests, and SHAP explanations tied to a validated model. Retail catalog presence was retained as an adoption proxy, not as a measure of demand intensity or sales."
    ],
}

NUMBERS = {
    1: [
        ("80", "SS2025 feature rows", "engineered_features_run_b865d32c_20261201.csv; proxy run notes; 2026-12-01"),
        ("24 / 56", "High-impact proxy / below-threshold rows", "proxy_model_run_bcd5e0bb_20261201.md; 2026-12-01"),
        ("2024-08-01 to 2024-11-30", "Approved SS2025 feature window", "build_engineered_features.py; 2026-12-01")
    ],
}

REFERENCES = [
    ("[1]", "Fu and Fisher (2023), project research notes on fashion color forecasting, social color terms, perceptual color matching, and retail demand; exact publication metadata to be confirmed."),
    ("[2]", "G. Sharma, W. Wu, and E. Dalal, “The CIEDE2000 Color-Difference Formula: Implementation Notes, Supplementary Test Data, and Mathematical Observations,” Color Research & Application, 2005."),
    ("[3]", "S. M. Lundberg and S.-I. Lee, “A Unified Approach to Interpreting Model Predictions,” Advances in Neural Information Processing Systems, 2017."),
    ("[4]", "National Bureau of Standards, Special Publication 440, Color: Universal Language and Dictionary of Names, ISCC-NBS color reference used by color_canonical."),
    ("[5]", "Project implementation files: build_engineered_features.py, train_trend_model.py, model_pipeline_common.py, and the documented SS2025 proxy run artifacts, accessed 2026-12-04.")
]


def text_of(el):
    return "".join(t.text or "" for t in el.findall(".//" + W("t")))


def clear_cell(cell):
    tcpr = cell.find(W("tcPr"))
    for child in list(cell):
        if child is not tcpr:
            cell.remove(child)


def make_para(text: str, template_p=None):
    p = ET.Element(W("p"))
    if template_p is not None:
        ppr = template_p.find(W("pPr"))
        if ppr is not None:
            p.append(copy.deepcopy(ppr))
    r = ET.SubElement(p, W("r"))
    rpr = ET.SubElement(r, W("rPr"))
    color = ET.SubElement(rpr, W("color"))
    color.set(W("val"), "FF0000")
    t = ET.SubElement(r, W("t"))
    if text.startswith(" ") or text.endswith(" "):
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return p


def fill_cell(cell, paragraphs):
    template = cell.find(W("p"))
    clear_cell(cell)
    for text in paragraphs:
        cell.append(make_para(text, template))


def fill_one_cell_table(tbl, paragraphs):
    cell = tbl.find(".//" + W("tc"))
    fill_cell(cell, paragraphs)


def set_table_rows(tbl, rows, start_row=1):
    tr_list = tbl.findall(W("tr"))
    for i, row_values in enumerate(rows):
        idx = start_row + i
        if idx >= len(tr_list):
            tr = copy.deepcopy(tr_list[-1])
            tbl.append(tr)
            tr_list.append(tr)
        tr = tr_list[idx]
        cells = tr.findall(W("tc"))
        for j, value in enumerate(row_values):
            if j < len(cells):
                fill_cell(cells[j], [value])


def mark_existing_table_red(tbl):
    for r in tbl.findall(".//" + W("r")):
        rpr = r.find(W("rPr"))
        if rpr is None:
            rpr = ET.Element(W("rPr"))
            r.insert(0, rpr)
        color = rpr.find(W("color"))
        if color is None:
            color = ET.SubElement(rpr, W("color"))
        color.set(W("val"), "FF0000")


def main():
    with zipfile.ZipFile(INPUT, "r") as zin:
        parts = {name: zin.read(name) for name in zin.namelist()}
    root = ET.fromstring(parts["word/document.xml"])
    body = root.find(W("body"))
    elems = list(body)
    tables = [el for el in elems if el.tag == W("tbl")]

    # Existing abstract answer is the first content table after the shared-facts table.
    mark_existing_table_red(tables[1])
    response_table_indexes = [3, 5, 7, 10, 13, 15, 17, 19, 21, 24, 26, 29, 32]
    for section_no, table_idx in enumerate(response_table_indexes, start=1):
        fill_one_cell_table(tables[table_idx], ANSWERS[section_no])

    # Fill the abstract answer's numbers table and keep all inserted values red.
    set_table_rows(tables[2], NUMBERS[1], start_row=1)
    mark_existing_table_red(tables[2])

    # Add short number/source rows to the remaining numbers tables.
    section_numbers = {
        4: [("80", "SS2025 feature rows", "engineered_features_run_b865d32c_20261201.csv; 2026-12-01")],
        6: [("267", "ISCC-NBS canonical colors", "NBS-SP-440 / color_canonical reference; 2026-11-30")],
        7: [("2024-08-01 to 2024-11-30", "SS2025 feature window", "build_engineered_features.py; 2026-12-01")],
        8: [("300", "Random-forest estimators in the supported training pipeline", "train_trend_model.py; 2026-12-04")],
        11: [("80", "Proxy-evaluated runway color contexts", "proxy_model_run_bcd5e0bb_20261201.md; 2026-12-01"), ("24", "High-impact proxy rows", "proxy_model_run_bcd5e0bb_20261201.md; 2026-12-01"), ("3", "Rows with Google Trends coverage in the proxy comparison", "proxy_model_run_bcd5e0bb_20261201.md; 2026-12-01")],
    }
    # Map section number to its numbers-table index: response table + 1.
    for section_no, rows in section_numbers.items():
        number_table_indexes = [4, 6, 8, 11, 14, 16, 18, 20, 22, 25, 27, 30, 33]
        table_idx = number_table_indexes[section_no - 1]
        if table_idx < len(tables):
            set_table_rows(tables[table_idx], rows, start_row=1)
            mark_existing_table_red(tables[table_idx])

    # Confirm/correct shared facts owned by Eric in the first table.
    shared = tables[0]
    corrections = {
        "F2": "Eric: retain as a shared fact; Omar should confirm the account counts.",
        "F4": "Eric: retain provisionally; verify against the final cleaned-copy manifest.",
        "F8": "Eric: corrected. The SS2025 training dataset used the 267-color ISCC-NBS system based on NBS Special Publication 440; color_canonical was the database reference.",
        "F9": "Eric: corrected for this report. The documented proxy run used 80 feature rows and did not use editorial or retail labels as model inputs; approved outcome-label coverage was handled separately.",
        "F10": "Eric: confirmed. Model grain was (color_id, season, year).",
        "F11": "Eric: corrected. SS2025 was the documented training/proxy season; a true multi-season train/dev/test split was not available for that run.",
        "F12": "Eric: confirmed database host label: tfashion-agents-db.",
        "F13": "Eric: corrected. The authoritative SS2025 color standard was the 267-color ISCC-NBS color_canonical reference; the prior lexicon-version wording should not be used as the canonical-standard statement.",
    }
    for tr in shared.findall(W("tr"))[1:]:
        cells = tr.findall(W("tc"))
        if not cells:
            continue
        ident = text_of(cells[0]).strip()
        if ident in corrections:
            fill_cell(cells[3], [corrections[ident]])

    # References table is table index 34 in the template.
    ref_tbl = tables[34]
    for idx, (num, citation) in enumerate(REFERENCES, start=1):
        rows = ref_tbl.findall(W("tr"))
        if idx >= len(rows):
            tr = copy.deepcopy(rows[-1])
            ref_tbl.append(tr)
            rows.append(tr)
        cells = rows[idx].findall(W("tc"))
        fill_cell(cells[0], [num])
        fill_cell(cells[1], [citation])
    mark_existing_table_red(ref_tbl)

    # Contribution, AI-use log, reflection, repository, and open issues.
    fill_one_cell_table(tables[35], [
        "The team member built and reviewed data-engineering stages for Vogue, social, Google Trends, editorial, and retail inputs. The team member also decided that ISCC-NBS was the authoritative canonical color standard, approved run UUID lineage, and defined the separation between pre-forecast X features and post-cutoff Y outcomes."
    ])
    set_table_rows(tables[36], [
        ("Codex / OpenAI GPT-5 session", "Code and documentation review", "Verified against repository code, staged CSVs, database schema findings, and run reports; unsupported metrics were marked unavailable."),
        ("Python standard-library/OOXML editing", "Answered report template", "Checked source template structure and preserved the original document as the reference."),
    ], start_row=1)
    mark_existing_table_red(tables[35]); mark_existing_table_red(tables[36])
    fill_one_cell_table(tables[37], [
        "AI helped inspect schemas, compare staging outputs, draft technical documentation, identify duplicate natural keys, and prepare report language. It was wrong or incomplete when it treated provisional proxy results as if they were validated supervised-model metrics, so the team required run IDs, source files, and code checks before accepting claims. The team would improve the process by freezing label policy and time-based holdouts before training, recording every metric in a run report, and separating generated prose from verified evidence."
    ])
    mark_existing_table_red(tables[37])
    set_table_rows(tables[38], [
        ("Repository and branch", "trend-forecasting-system-final/trend-forecasting-system; branch to be confirmed"),
        ("Folders or files for your module", "build_engineered_features.py; train_trend_model.py; model_pipeline_common.py; files/ engineered-feature and staging artifacts"),
        ("Ready for public repo (keys removed, requirements file, random seeds)", "[ ] No, by ________ — verify credentials, environment variables, dependencies, and reproducibility before publication"),
        ("Functions to show in the Appendix", "derive_feature_window; fetch_runway_context; build_proxy_score; build_model; split_by_time; evaluate"),
        ("Individual LinkedIn, Medium or GitHub post", "Link or planned date: to be supplied by Eric"),
    ], start_row=1)
    mark_existing_table_red(tables[38])
    set_table_rows(tables[39], [
        ("True multi-season train/dev/test split", "Project team", "Before validated supervised training"),
        ("Complete approved editorial and retail outcome coverage", "Project team", "Before outcome-model claims"),
        ("Final bibliographic details and shared-fact confirmations", "Eric / project team", "Before final report submission"),
    ], start_row=1)
    mark_existing_table_red(tables[39])

    parts["word/document.xml"] = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, data in parts.items():
            zout.writestr(name, data)
    print(OUTPUT)


if __name__ == "__main__":
    main()
