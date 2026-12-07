"""Descriptive color names computed from CIE LCh (D65) alone; independent of the project color lexicon.

Rules, first match wins (L* lightness 0-100, C* chroma, h hue angle in degrees, CIELAB):
  neutral     C < 5 (or L < 18 and C < 8): black / very dark gray / dark gray / gray / light gray / off-white / white
  off-white   L >= 85 and C < 12
  burgundy    red hues, L < 30            navy      blue hues, L < 25
  rust        h 35-60, L < 50, C >= 55    brown     h 30-105, L < 50 ("dark" L < 25, "grayish" C < 15)
  olive       h 95-125, L < 60            beige/tan h 50-105, C < 30 (beige L >= 75)
  mustard     h 75-100, L < 82, C >= 40   coral     h 30-55, L >= 55, C >= 40
  pink        red hues, L >= 65           lavender  h 300-345, L >= 60
  otherwise   hue family + modifiers: "dark" (L < 35) / "light" (L >= 72 and C < 45), "grayish" (C < 15)
Hue families follow the CIELAB hue angles of reference colors (red ~25-40, orange ~65, yellow ~100, green ~136,
teal ~196, blue ~265-300, violet ~312, purple ~328).
"""
from __future__ import annotations

import math

HUE_FAMILIES = [(18, "red"), (45, "orange"), (75, "yellow"), (110, "yellow-green"), (125, "green"),
                (165, "teal"), (215, "blue"), (305, "violet"), (320, "purple"), (345, "red")]
NEUTRALS = [(15, "black"), (30, "very dark gray"), (45, "dark gray"), (62, "gray"), (80, "light gray"),
            (92, "off-white")]


def hue_family(h: float) -> str:
    name = "red"
    for start, family in HUE_FAMILIES:
        if h >= start:
            name = family
    return name


def describe_lch(l: float, c: float, h: float) -> str:
    if c < 5 or (l < 18 and c < 8):
        return next((name for limit, name in NEUTRALS if l < limit), "white")
    if l >= 85 and c < 12:
        return "off-white"
    reddish = h >= 345 or h < 45
    if reddish and l < 30:
        return "burgundy"
    if 250 <= h < 305 and l < 25:
        return "navy"
    if 35 <= h < 60 and l < 50 and c >= 55:
        return "rust"
    if 30 <= h < 105 and l < 50:
        return ("dark " if l < 25 else "") + ("grayish " if c < 15 else "") + "brown"
    if 95 <= h < 125 and l < 60:
        return ("dark " if l < 30 else "") + "olive"
    if 50 <= h < 105 and c < 30:
        return "beige" if l >= 75 else "tan"
    if 75 <= h < 100 and l < 82 and c >= 40:
        return "mustard"
    if 30 <= h < 55 and l >= 55 and c >= 40:
        return "coral"
    if reddish and l >= 65:
        return "pink"
    if 300 <= h < 345 and l >= 60:
        return "lavender"
    lightness = "dark " if l < 35 else "light " if l >= 72 and c < 45 else ""
    return lightness + ("grayish " if c < 15 else "") + hue_family(h)


def describe_lab(l: float, a: float, b: float) -> str:
    return describe_lch(l, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360)
