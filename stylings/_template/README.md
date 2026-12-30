# Styling template

Copy this folder to add another EtherOS styling.

1. Copy `stylings/_template` to `stylings/your-pack-name`.
2. Rename `template.etheros-styling.json` to `your-pack-name.etheros-styling.json`.
3. Replace the title, banner, accent, and app designs.
4. Add the pack to `stylings/catalog.json`.
5. Run `python3 scripts/validate_styling.py` on the new JSON file.
6. Import that JSON in EtherOS.

Keep `"format": "etheros-styling-v1"`. The rules for app ids, colors, and custom elements are in `stylings/README.md`.
