# EtherOS Stylings

EtherOS styling packs for [https://techblock.top/etheros/](https://techblock.top/etheros/).

Every styling lives in its own top-level folder named after the pack. Import a pack in EtherOS from **MCP & Tutorials → App & Element Designer → Import Styling**.

On this GitHub copy, the EtherWallet images in `etherwallet.etheros-styling/overlays/` and `etherwallet.etheros-styling/docs/tutorial.mp4` are not uploaded yet. The styling JSON does not need them.

## Stylings

| Styling | Folder | Import file | Apps | Extra |
| --- | --- | --- | --- | --- |
| EtherWallet | `etherwallet.etheros-styling/` | `etherwallet.etheros-styling/etherwallet.etheros-styling.json` | Wallet, Uniswap, Bridge, Privacy Vault | [Guide](etherwallet.etheros-styling/docs/GUIDE.md), overlay, recorder |
| Tech Block Domains | `techblock-domains.etheros-styling/` | `techblock-domains.etheros-styling/techblock-domains.etheros-styling.json` | Domains, Email, Web3 Browser | [README](techblock-domains.etheros-styling/README.md) |

`catalog.json` lists the same packs in machine-readable form.

## Tree

```text
etherwallet.etheros-styling/
  README.md                              Pack overview
  etherwallet.etheros-styling.json       EtherWallet import file
  overlays/                              Custom wallet screens and art (not imported)
  docs/
    GUIDE.md                             EtherWallet walkthrough
    tutorial.mp4                         Finished tutorial (not uploaded yet)
techblock-domains.etheros-styling/
  README.md                              Pack overview and demo notes
  techblock-domains.etheros-styling.json Tech Block Domains import file
_template/                               Starter folder to copy
catalog.json                             List of every styling
scripts/
  validate_styling.py                    Check a styling file before import
  record/                                Live EtherOS recorders
README.md                                This index
```

A styling JSON is the file EtherOS imports. Artwork and a full custom overlay cannot travel inside that JSON, so a pack keeps them under its own `overlays/` folder. Notes, screenshots, and videos for a pack live under the pack's own `docs/` folder.

## Import a styling

1. Open [https://techblock.top/etheros/](https://techblock.top/etheros/) and boot with a generated demonstration phrase.
2. Open **MCP & Tutorials** → **App & Element Designer**.
3. Click **Import Styling** and choose `<pack-name>.etheros-styling/<pack-name>.etheros-styling.json`.
4. EtherOS merges imported styles. Packs that touch different apps can be used together.

EtherOS styling files restyle native app windows. Custom artwork and full replacement overlays stay in the pack's `overlays/` folder.

## Add a styling

1. Copy `_template` to a new top-level folder named `<pack-name>.etheros-styling`, for example `night-market.etheros-styling`.
2. Rename `template.etheros-styling.json` to `<pack-name>.etheros-styling.json`.
3. Edit the pack `README.md` with the name, the apps it restyles, and the import file.
4. Edit the JSON:
   - Keep `"format": "etheros-styling-v1"`.
   - Put one design object under `designs` for each EtherOS app id.
   - Use a `#RRGGBB` accent, a supported surface tone, corner radius, and density.
   - Keep banners at 180 characters or fewer, and titles at 80 characters or fewer.
5. Add the pack to `catalog.json` and to the table above.
6. If the pack needs custom screens or generated art, put those files in `<pack-name>.etheros-styling/overlays/`. If it needs a guide or video, put them in `<pack-name>.etheros-styling/docs/`.
7. Validate it:

```bash
python3 scripts/validate_styling.py <pack-name>.etheros-styling/<pack-name>.etheros-styling.json
```

8. Import the JSON in EtherOS and open each restyled window.

## Pack folder

```text
<pack-name>.etheros-styling/
  README.md
  <pack-name>.etheros-styling.json
  overlays/          optional: custom screens, CSS, JS, art
  docs/              optional: guide, screenshots, video
```

Use the same name for the folder and the JSON file. Do not put import files in the repository root.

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

An EtherOS styling file restyles native app windows: accent, surface, corners, density, title, banner, highlights, element overrides, and custom chips. Generated artwork and a full custom overlay stay in the pack's `overlays/` folder.

## Safety

- Use a generated demonstration phrase for every recording and import check.
- Approve only the tokens and amount the current action needs.
- Keep MCP session tokens out of git, screenshots, and chat.
