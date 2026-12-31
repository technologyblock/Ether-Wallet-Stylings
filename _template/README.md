# Styling template

Copy this folder to add another EtherOS styling.

1. Copy `_template` to `<pack-name>.etheros-styling`, for example `night-market.etheros-styling`.
2. Rename `template.etheros-styling.json` to `<pack-name>.etheros-styling.json`.
3. Replace the title, banner, accent, and app designs.
4. Add the pack to `catalog.json` and to the styling table in the repository `README.md`.
5. Run `python3 scripts/validate_styling.py <pack-name>.etheros-styling/<pack-name>.etheros-styling.json`.
6. Import that JSON in EtherOS.
7. If the pack needs custom screens, add `<pack-name>.etheros-styling/overlays/`. If it needs a guide or video, add `<pack-name>.etheros-styling/docs/`.

Keep `"format": "etheros-styling-v1"`. The rules for app ids, colors, and custom elements are in the repository `README.md`.
