# EtherOS stylings

This repository holds EtherOS styling packs for [https://techblock.top/etheros/](https://techblock.top/etheros/). EtherWallet is the first pack. Each later look gets its own folder under `stylings/`.

Import a pack in EtherOS from **MCP & Tutorials → App & Element Designer → Import Styling**.

On this GitHub copy, the EtherWallet images in `overlays/etherwallet/` and `docs/etherwallet/tutorial.mp4` are not uploaded yet. The styling JSON does not need them.

## Tree

```text
stylings/
  README.md                          How to add the next pack
  catalog.json                       List of every pack
  _template/                         Starter folder to copy
  etherwallet/                       First import pack
overlays/
  etherwallet/                       Custom wallet screens and art for that pack
docs/
  etherwallet/
    GUIDE.md                         EtherWallet walkthrough
    tutorial.mp4                     Finished tutorial
scripts/
  validate_styling.py                Check a styling file before import
  record/                            Live EtherOS recorders
README.md                            This index
```

A styling JSON is the file EtherOS imports. Artwork and a full custom overlay cannot travel inside that JSON, so they live in `overlays/<pack>/` when a pack needs them. Notes, screenshots, and videos for a pack live in `docs/<pack>/`.

## Packs

| Pack | Import file | Overlay | Guide |
| --- | --- | --- | --- |
| [EtherWallet](stylings/etherwallet/README.md) | `stylings/etherwallet/etherwallet.etheros-styling.json` | `overlays/etherwallet/` | [docs/etherwallet/GUIDE.md](docs/etherwallet/GUIDE.md) |

`stylings/catalog.json` lists the same packs. Add a row there when a new pack is ready.

## Add a styling

1. Copy `stylings/_template` to `stylings/<pack-name>`. Use a short lowercase name.
2. Rename the JSON file to `<pack-name>.etheros-styling.json`.
3. Edit that pack's `README.md` and the JSON.
4. Add the pack to `stylings/catalog.json` and to the table above.
5. If the pack needs custom screens or art, add `overlays/<pack-name>/`.
6. If the pack needs a walkthrough or video, add `docs/<pack-name>/`.
7. Validate the JSON:

```bash
python3 scripts/validate_styling.py stylings/<pack-name>/<pack-name>.etheros-styling.json
```

The full rules are in [stylings/README.md](stylings/README.md).

## Import EtherWallet

1. Open [https://techblock.top/etheros/](https://techblock.top/etheros/) and boot with a generated demonstration phrase.
2. Open **MCP & Tutorials**.
3. Open the **App & Element Designer** tab.
4. Click **Import Styling** and choose `stylings/etherwallet/etherwallet.etheros-styling.json`.

The import restyles the wallet, swap, bridge, and privacy windows. The walkthrough for those screens is in [docs/etherwallet/GUIDE.md](docs/etherwallet/GUIDE.md).

## Safety

- Use a generated demonstration phrase for every recording and import check.
- Approve only the tokens and amount the current action needs.
- Keep MCP session tokens out of git, screenshots, and chat.
