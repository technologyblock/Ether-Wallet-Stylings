#!/usr/bin/env python3
"""Validate an EtherOS etheros-styling-v1 file before import."""

import json
import re
import sys
from pathlib import Path

APPS = {
    "browser", "wallet", "domains", "email", "agent", "uniswap", "aave", "bridge",
    "opensea", "privacy", "explorer", "chain_explorer", "settings", "mcp", "phone",
    "messages", "gps", "calculator", "clock", "calendar", "notes", "converter",
    "thumbnailer",
}
TONES = {"default", "obsidian", "midnight", "emerald-slate", "warm-paper"}
RADII = {"sharp", "rounded", "soft"}
DENSITY = {"comfortable", "compact"}
KINDS = {"banner", "badge", "note", "card"}
PROPS = {
    "color", "background-color", "border-color", "border-width", "border-style",
    "border-radius", "outline-color", "accent-color", "font-size", "font-weight",
    "font-family", "letter-spacing", "line-height", "padding", "padding-top",
    "padding-right", "padding-bottom", "padding-left", "margin", "margin-top",
    "margin-right", "margin-bottom", "margin-left", "gap", "opacity", "box-shadow",
    "text-transform", "text-decoration",
}
FORBIDDEN_KEYS = {"__proto__", "constructor", "prototype"}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
ELEMENT_ID = re.compile(r"^[a-zA-Z0-9._:-]{1,80}$")
FONT = re.compile(r"^[a-zA-Z0-9\s,\"'-]{1,120}$")
VAR = re.compile(r"^var\(\s*--[a-z0-9-]{1,40}\s*\)$", re.I)
MAX_BYTES = 500_000


def fail(message):
    raise SystemExit(message)


def check_keys(value, path):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in FORBIDDEN_KEYS:
                fail(f"{path}: forbidden key {key}")
            check_keys(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            check_keys(child, f"{path}[{index}]")


def check_text(value, limit, path):
    if not isinstance(value, str):
        fail(f"{path}: must be text")
    if "<" in value or ">" in value:
        fail(f"{path}: cannot contain < or >")
    if len(value) > limit:
        fail(f"{path}: longer than {limit} characters")


def check_styles(styles, path):
    if not isinstance(styles, dict):
        fail(f"{path}: styles must be an object")
    if len(styles) > 24:
        fail(f"{path}: more than 24 style properties")
    for prop, value in styles.items():
        if prop not in PROPS:
            fail(f"{path}: unsupported style {prop}")
        if not isinstance(value, str) or not value or len(value) > 120:
            fail(f"{path}.{prop}: style value must be 1 to 120 characters")
        lowered = value.lower()
        if any(token in lowered for token in ("url(", "expression(", "javascript:", "vbscript:", "data:", "@import", "!important")):
            fail(f"{path}.{prop}: style value uses a blocked token")
        if any(char in value for char in ";{}<>\\"):
            fail(f"{path}.{prop}: style value uses a blocked character")
        if "var(" in lowered and not VAR.match(value):
            fail(f"{path}.{prop}: only a plain CSS variable is allowed")
        if prop == "font-family" and not FONT.match(value):
            fail(f"{path}.{prop}: font family is not allowed")


def check_design(app, design):
    path = f"designs.{app}"
    if app not in APPS:
        fail(f"{path}: unknown EtherOS app id")
    if not isinstance(design, dict):
        fail(f"{path}: design must be an object")
    if not isinstance(design.get("accentHex"), str) or not HEX.match(design["accentHex"].strip()):
        fail(f"{path}.accentHex: must be #RRGGBB")
    if design.get("surfaceTone") not in TONES:
        fail(f"{path}.surfaceTone: unsupported value")
    if design.get("cornerRadius") not in RADII:
        fail(f"{path}.cornerRadius: unsupported value")
    if design.get("density") not in DENSITY:
        fail(f"{path}.density: unsupported value")
    if "customTitle" in design:
        check_text(design["customTitle"], 80, f"{path}.customTitle")
    if "bannerText" in design:
        check_text(design["bannerText"], 180, f"{path}.bannerText")
    highlights = design.get("elementHighlights", {})
    if highlights and not isinstance(highlights, dict):
        fail(f"{path}.elementHighlights: must be an object")
    for key in highlights:
        if key not in {"headerBar", "buttonsOutline", "cardBorders"}:
            fail(f"{path}.elementHighlights: unknown flag {key}")
        if not isinstance(highlights[key], bool):
            fail(f"{path}.elementHighlights.{key}: must be true or false")
    elements = design.get("elements", {})
    if elements:
        if not isinstance(elements, dict):
            fail(f"{path}.elements: must be an object")
        if len(elements) > 40:
            fail(f"{path}.elements: more than 40 elements")
        for element_id, element in elements.items():
            element_path = f"{path}.elements.{element_id}"
            if not ELEMENT_ID.match(element_id):
                fail(f"{element_path}: invalid element id")
            if not isinstance(element, dict):
                fail(f"{element_path}: must be an object")
            if "label" in element:
                check_text(element["label"], 80, f"{element_path}.label")
            if "styles" in element:
                check_styles(element["styles"], f"{element_path}.styles")
    custom = design.get("customElements", [])
    if custom:
        if not isinstance(custom, list):
            fail(f"{path}.customElements: must be a list")
        if len(custom) > 12:
            fail(f"{path}.customElements: more than 12 custom elements")
        seen = set()
        for index, element in enumerate(custom):
            element_path = f"{path}.customElements[{index}]"
            if not isinstance(element, dict):
                fail(f"{element_path}: must be an object")
            element_id = element.get("id")
            if not isinstance(element_id, str) or not ELEMENT_ID.match(element_id):
                fail(f"{element_path}.id: invalid custom element id")
            if element_id in seen:
                fail(f"{element_path}.id: duplicate custom element id")
            seen.add(element_id)
            if element.get("kind") not in KINDS:
                fail(f"{element_path}.kind: unsupported kind")
            check_text(element.get("text", ""), 240, f"{element_path}.text")
            if not element.get("text"):
                fail(f"{element_path}.text: must not be empty")
            if "styles" in element:
                check_styles(element["styles"], f"{element_path}.styles")


def validate(path):
    raw = path.read_bytes()
    if len(raw) > MAX_BYTES:
        fail(f"{path}: larger than 500 KB")
    try:
        data = json.loads(raw.decode())
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"{path}: not valid JSON ({exc})")
    if not isinstance(data, dict):
        fail(f"{path}: expected a JSON object")
    check_keys(data, path.name)
    if data.get("format") != "etheros-styling-v1":
        fail(f"{path}: format must be etheros-styling-v1")
    designs = data.get("designs")
    if not isinstance(designs, dict) or not designs:
        fail(f"{path}: designs must be a non-empty object")
    for app, design in designs.items():
        check_design(app, design)
    print(f"ok {path} ({len(designs)} app design{'s' if len(designs) != 1 else ''})")


def main():
    if len(sys.argv) < 2:
        fail("Usage: python3 scripts/validate_styling.py <styling.json> [more.json]")
    for name in sys.argv[1:]:
        validate(Path(name))


if __name__ == "__main__":
    main()
