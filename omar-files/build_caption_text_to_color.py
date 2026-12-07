from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from Social_Color_Extractions.color_text_matcher import ColorMatcher
from AWS_Lambda_Pipeline.src.pipeline.colorspace import ciede2000, hex_to_rgb, srgb_to_lab

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Social_Color_Extractions" / "Caption_Text_To_Color"
ISCC = ROOT / "ISCC-NBS_Colour_Standard.csv"
APPAREL_WORD_RE = re.compile(r"\b(?:dress|gown|coat|jacket|blazer|suit|skirt|shirt|top|knit|sweater|cardigan|trench|trouser|pants|jean|shorts|denim|leather|silk|satin|lace|tulle|velvet|wool|cashmere|linen|tweed|sequin|fabric|outfit|look|ensemble|wear|wearing|tailoring|tailored|bodysuit|corset|cape|vest|tee|hoodie|parka|bomber|kaftan|sari|jumpsuit|fashion|runway)\b", re.I)
NAME_COLOR_TERMS = {"amber", "brown", "coral", "jade", "olive", "pearl", "rose", "ruby", "violet"}
PROPER_NAME_MARKERS = {
    "records", "recordings", "publishing", "production", "productions", "studio", "studios", "company",
    "companies", "inc", "ltd", "label", "labels", "university", "museum", "awards", "prize", "foundation",
    "agency", "press", "school", "festival", "house", "music", "gallery", "fashion week",
}
CREDIT_PHRASES = {"courtesy of", "written by", "performed by", "released by", "published by", "music by",
                  "directed by", "photographer:", "stylist:", "creative director:", "art director:"}


def likely_proper_name_match(text: str, term: str) -> bool:
    """Reject a color token when it is capitalized as a surname/name in running text."""
    if not term:
        return False
    escaped = re.escape(term)
    for m in re.finditer(rf"\b{escaped}\b", text, flags=re.I):
        token = m.group(0)
        left = text[max(0, m.start() - 90):m.start()]
        right = text[m.end():min(len(text), m.end() + 90)]
        window = (left + token + right).lower()
        if any(phrase in window for phrase in CREDIT_PHRASES):
            return True
        nearby_words = re.findall(r"\b[A-Z][a-z]{1,30}\b", left + " " + right)
        nearby_markers = set(re.findall(r"\b[a-z][a-z ]{2,30}\b", window))
        if any(marker in window for marker in PROPER_NAME_MARKERS):
            return True
        if token[:1].isupper() and len(nearby_words) >= (2 if " " in term else 1) and m.start() > 0 and text[:m.start()].rstrip()[-1:] not in ".!?\n:":
            return True
        if token[:1].isupper() and re.search(r"\b[A-Z][a-z]{1,30}\s+" + escaped + r"\s+[A-Z][a-z]{1,30}\b", text):
            return True
    return False


def standard_table():
    std = pd.read_csv(ISCC, dtype=str, keep_default_na=False)
    std = std[["Std name (ISCC-NBS)", "Std hex"]]
    std = std[std["Std hex"].str.match(r"^#[0-9A-Fa-f]{6}$")].drop_duplicates("Std hex").reset_index(drop=True)
    labs = srgb_to_lab(np.array([hex_to_rgb(v) for v in std["Std hex"]], dtype=np.uint8))
    return std, labs


def iscc_match(hex_value: str, std: pd.DataFrame, std_lab: np.ndarray):
    try:
        lab = srgb_to_lab(np.array([hex_to_rgb(hex_value)], dtype=np.uint8))[0]
        d = ciede2000(lab, std_lab)
        i = int(np.argmin(d))
        return std.iloc[i]["Std name (ISCC-NBS)"], std.iloc[i]["Std hex"], round(float(d[i]), 4), "Mapped"
    except Exception:
        return "", "", "", "Unmapped"


def matcher_objects():
    matcher = ColorMatcher()
    colors = matcher.colors.set_index("color_id").to_dict("index")
    return matcher, colors


def make_row(platform, post, media, matcher, lex_colors, std, std_lab, source_file):
    text = str(post.get("caption_text", post.get("text", "")) or "")
    clean = str(post.get("caption_clean", "") or "")
    analysis_text = text if text.strip() else clean
    matches, reviews = matcher.match_text(analysis_text)
    hashtags = post.get("hashtags", "")
    tags = [x for x in re.split(r"[\s,;]+", str(hashtags)) if x]
    matches += matcher.match_hashtags(tags)
    unique = []
    seen = set()
    for m in matches:
        if likely_proper_name_match(analysis_text, m.term):
            reviews.append(type("Review", (), {"kind": "excluded_proper_name", "term": m.term})())
            continue
        key = (m.color_id, m.term, m.source)
        if key not in seen:
            seen.add(key); unique.append(m)
    candidates = "; ".join(sorted({r.term for r in reviews if r.kind == "candidate_unmatched"}))
    review_reasons = "; ".join(sorted({r.kind + ":" + r.term for r in reviews if r.kind != "candidate_unmatched"}))
    apparel_context = bool(APPAREL_WORD_RE.search(analysis_text))
    if not unique:
        unique = [None]
    rows = []
    for m in unique:
        info = lex_colors.get(m.color_id, {}) if m else {}
        lex_hex = str(info.get("hex", ""))
        iscc_name, iscc_hex, iscc_de, mapping = iscc_match(lex_hex, std, std_lab) if lex_hex else ("", "", "", "Unmapped")
        rows.append({
            "platform": platform, "source_file": str(source_file), "account_name": post.get("account_name", post.get("scraped_account", "")),
            "account_handle": post.get("account_handle", post.get("author_username", "")),
            "post_id": post.get("post_id", post.get("tweet_id", post.get("id", ""))),
            "post_url": post.get("post_url", post.get("tweet_url", post.get("url", ""))),
            "created_at": post.get("created_at", ""), "season_window": post.get("season_window", ""),
            "post_type": post.get("post_type", post.get("type", "")), "media_count": post.get("media_count", ""),
            "media_indices": media.get("media_indices", ""), "media_urls": media.get("media_urls", ""),
            "original_caption_or_text": text, "clean_caption_or_text": clean,
            "hashtags": str(post.get("hashtags", "") or ""),
            "color_hashtags": "; ".join(sorted({m.snippet for m in matches if m.source == "hashtag"})),
            "lexicon_term": m.term if m else "", "lexicon_color_name": m.color_name if m else "",
            "lexicon_color_id": m.color_id if m else "", "lexicon_hex": lex_hex,
            "lexicon_color_family": info.get("color_family", "") if m else "",
            "lexicon_term_source": info.get("source", "") if m else "", "match_source": m.source if m else "",
            "match_type": m.match_type if m else "", "match_weight": m.weight if m else "",
            "match_snippet": m.snippet if m else "", "apparel_context_present": apparel_context,
            "iscc_nbs_std_name": iscc_name, "iscc_nbs_std_hex": iscc_hex,
            "iscc_nbs_delta_e_2000": iscc_de, "iscc_mapping_status": mapping,
            "color_match_status": "Matched" if m else "No lexicon color term",
            "unmatched_color_candidates": candidates, "review_reasons": review_reasons,
            "confidence": "high" if m and m.weight >= 0.9 and apparel_context and not reviews else "moderate" if m else "low",
            "review_required": bool((not m) or candidates or review_reasons or (m and not apparel_context)),
            "matching_method": "Project lexicon normalized n-gram/hashtag matching with stop-phrase, context, ambiguity, and candidate logging; ISCC-NBS nearest Std hex by CIELAB/D65 + CIEDE2000",
        })
    return rows


def instagram_records(matcher, colors, std, std_lab):
    rows = []
    for media_file in sorted((ROOT / "Instagram_Original_Data").rglob("*instagram_media_apparel_only*.csv")):
        folder = media_file.parent
        posts_files = list(folder.glob("*instagram_posts_cleaned*.csv"))
        if not posts_files:
            continue
        posts = pd.read_csv(posts_files[0], dtype=str, keep_default_na=False).fillna("")
        media = pd.read_csv(media_file, dtype=str, keep_default_na=False).fillna("")
        if "post_id" not in posts or "post_id" not in media:
            continue
        media_group = media.groupby("post_id", sort=False)
        for _, p in posts.iterrows():
            pid = str(p.get("post_id", ""));
            if pid not in set(media_group.groups):
                continue
            g = media_group.get_group(pid)
            m = {"media_indices": "; ".join(g.get("media_index", pd.Series(dtype=str)).astype(str)),
                 "media_urls": " | ".join(g.get("media_url", pd.Series(dtype=str)).astype(str))}
            post = p.to_dict(); post["account_name"] = post.get("scraped_account", "")
            rows.extend(make_row("Instagram", post, m, matcher, colors, std, std_lab, posts_files[0]))
    return rows


def x_records(matcher, colors, std, std_lab):
    media_files = sorted((ROOT / "X_Original_Data").rglob("*x_media_apparel_only*.csv"))
    wanted = set()
    media_meta = {}
    for mf in media_files:
        media = pd.read_csv(mf, dtype=str, keep_default_na=False).fillna("")
        for tid, g in media.groupby("tweet_id", sort=False):
            tid = str(tid); wanted.add(tid)
            media_meta[tid] = {"media_indices": "; ".join(g.get("media_index", pd.Series(dtype=str)).astype(str)),
                               "media_urls": " | ".join(g.get("image_url", pd.Series(dtype=str)).astype(str)),
                               "source_file": mf}
    rows = []
    original_files = sorted((ROOT / "X_Original_Data").glob("*.csv"))
    for of in original_files:
        cols = pd.read_csv(of, nrows=0).columns
        wanted_cols = [c for c in ["id", "text", "raw/text", "created_at", "author_username", "raw/author/username", "tweet_url", "url", "type"] if c in cols]
        if "id" not in wanted_cols:
            continue
        data = pd.read_csv(of, dtype=str, keep_default_na=False, usecols=wanted_cols).fillna("")
        for _, p in data.iterrows():
            tid = str(p.get("id", ""))
            if tid not in wanted:
                continue
            post = p.to_dict(); post["tweet_id"] = tid; post["account_name"] = post.get("author_username", "")
            if not post.get("text") and post.get("raw/text"): post["text"] = post.get("raw/text")
            if not post.get("tweet_url"): post["tweet_url"] = post.get("url", "")
            post["hashtags"] = " ".join(re.findall(r"#[\w]+", str(post.get("text", ""))))
            rows.extend(make_row("X", post, media_meta[tid], matcher, colors, std, std_lab, of))
    if rows:
        return rows
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    matcher, colors = matcher_objects(); std, std_lab = standard_table()
    insta = pd.DataFrame(instagram_records(matcher, colors, std, std_lab))
    x = pd.DataFrame(x_records(matcher, colors, std, std_lab))
    insta.to_csv(OUT / "Instagram - Caption_Text_To_Color.csv", index=False, encoding="utf-8-sig")
    x.to_csv(OUT / "X - Caption_Text_To_Color.csv", index=False, encoding="utf-8-sig")
    print({"instagram_rows": len(insta), "instagram_posts": insta.post_id.nunique() if len(insta) else 0,
           "x_rows": len(x), "x_posts": x.post_id.nunique() if len(x) else 0, "output": str(OUT)})


if __name__ == "__main__":
    main()
