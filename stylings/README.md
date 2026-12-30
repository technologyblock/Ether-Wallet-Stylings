# Styling packs

Every EtherOS styling lives here, one folder per pack. EtherWallet is the first pack. Add the next look beside it. Do not put import files in the repository root.

Each pack is one EtherOS import file in the `etheros-styling-v1` format. Import that JSON in EtherOS from **MCP & Tutorials → App & Element Designer → Import Styling**.

## Pack folder

```text
stylings/<pack-name>/
  README.md
  <pack-name>.etheros-styling.json
```

Use the same short lowercase name for the folder and the JSON file.

## Packs

| Pack | Import file | Apps |
| --- | --- | --- |
| [EtherWallet](etherwallet/README.md) | `stylings/etherwallet/etherwallet.etheros-styling.json` | Wallet, Uniswap, Bridge, Privacy Vault |

`catalog.json` lists the same packs. Update it when you add another one.

## Add a styling

1. Copy `stylings/_template` to a new folder. Use a short lowercase name, for example `stylings/night-market`.
2. Rename the JSON file to match the folder, for example `night-market.etheros-styling.json`.
3. Edit the pack `README.md` with the name, the apps it restyles, and the import file.
4. Edit the JSON:
   - Keep `"format": "etheros-styling-v1"`.
   - Put one design object under `designs` for each EtherOS app id.
   - Use a `#RRGGBB` accent, a supported surface tone, corner radius, and density.
   - Keep banners at 180 characters or fewer, and titles at 80 characters or fewer.
5. Add the pack to `stylings/catalog.json` and to the pack table in the repository `README.md`.
6. Validate it:

```bash
python3 scripts/validate_styling.py stylings/night-market/night-market.etheros-styling.json
```

7. Import the JSON in EtherOS and open each restyled window.

If the pack needs custom screens or generated art, put those files in `overlays/<pack-name>/`. If it needs a guide or a video, put them in `docs/<pack-name>/`.

The starter file is `stylings/_template/template.etheros-styling.json`. It is a valid import, and it is only a starting point.

## EtherOS app ids

Use these ids as keys in `designs`:

`browser`, `wallet`, `domains`, `email`, `agent`, `uniswap`, `aave`, `bridge`, `opensea`, `privacy`, `explorer`, `chain_explorer`, `settings`, `mcp`, `phone`, `messages`, `gps`, `calculator`, `clock`, `calendar`, `notes`, `converter`, `thumbnailer`

## Allowed values

| Field | Allowed values |
| --- | --- |
| `accentHex` | `#` plus six hex digits, for example `#0E7490` |
| `surfaceTone` | `default`, `obsidian`, `midnight`, `emerald-slate`, `warm-paper` |
| `cornerRadius` | `sharp`, `rounded`, `soft` |
| `density` | `comfortable`, `compact` |
| Custom element `kind` | `banner`, `badge`, `note`, `card` |

A design may also set `customTitle`, `bannerText`, `elementHighlights`, `elements`, and `customElements`.

`elementHighlights` accepts `headerBar`, `buttonsOutline`, and `cardBorders`.

Custom elements need an `id`, a `kind`, and `text`. A pack can include up to 12 custom elements per app.

Style properties EtherOS keeps:

`color`, `background-color`, `border-color`, `border-width`, `border-style`, `border-radius`, `outline-color`, `accent-color`, `font-size`, `font-weight`, `font-family`, `letter-spacing`, `line-height`, `padding`, `padding-top`, `padding-right`, `padding-bottom`, `padding-left`, `margin`, `margin-top`, `margin-right`, `margin-bottom`, `margin-left`, `gap`, `opacity`, `box-shadow`, `text-transform`, `text-decoration`

Style values cannot use `url()`, `data:`, `javascript:`, or `!important`. Keep each value at 120 characters or fewer. The whole file must stay under 500 KB.

## What a styling file changes

An EtherOS styling file restyles native app windows: accent, surface, corners, density, title, banner, highlights, element overrides, and custom chips. Generated artwork and a full custom overlay stay in `overlays/<pack-name>/`.
