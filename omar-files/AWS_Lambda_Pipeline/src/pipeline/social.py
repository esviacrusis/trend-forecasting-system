"""Access to the vendored Social_Color_Extractions modules and lexicon.

The build copies color_text_matcher.py, extract_social_colors.py, social_sources.py and the lexicon CSVs
unchanged into <package>/social/, so the cloud text step runs exactly the local matching code.
SOCIAL_DIR overrides the location (local tests point it at the project folder).
"""
from __future__ import annotations

import os
import sys
from functools import lru_cache
from pathlib import Path

import pandas as pd

SOCIAL_DIR = Path(os.environ.get("SOCIAL_DIR") or Path(__file__).resolve().parent.parent / "social")
TERMS_CSV = SOCIAL_DIR / "color_terms.csv"
STOP_CSV = SOCIAL_DIR / "color_stop_phrases.csv"

sys.dont_write_bytecode = True
if str(SOCIAL_DIR) not in sys.path:
    sys.path.insert(0, str(SOCIAL_DIR))


@lru_cache(maxsize=1)
def canonical_colors() -> pd.DataFrame:
    """color_id, color_name, hex, color_family for the canonical lexicon colors."""
    terms = pd.read_csv(TERMS_CSV, dtype=str, encoding="utf-8-sig").fillna("")
    canon = terms[terms["term_type"] == "canonical"]
    return (canon[["color_id", "color_name", "hex", "color_family"]]
            .drop_duplicates("color_id").reset_index(drop=True))


@lru_cache(maxsize=1)
def matcher():
    from color_text_matcher import ColorMatcher
    return ColorMatcher(TERMS_CSV, STOP_CSV)
