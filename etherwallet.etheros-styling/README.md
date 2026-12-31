# EtherWallet styling

This pack restyles the EtherOS wallet flow with the EtherWallet look.

Import file: `etherwallet.etheros-styling/etherwallet.etheros-styling.json`

| EtherOS app | Title after import |
| --- | --- |
| `wallet` | EtherWallet |
| `uniswap` | EtherWallet Swap |
| `bridge` | EtherWallet Bridge |
| `privacy` | EtherWallet Guard |

The wallet window also shows Exact spend, Slippage lock, and Chain check.

The generated wallet art in `overlays/` and the tutorial video in `docs/` are not uploaded to this GitHub copy yet. The styling JSON does not need them.

The full custom overlay stays in `overlays/`. The walkthrough is in [docs/GUIDE.md](docs/GUIDE.md). This JSON is the file EtherOS imports.

Validate before import:

```bash
python3 scripts/validate_styling.py etherwallet.etheros-styling/etherwallet.etheros-styling.json
```
