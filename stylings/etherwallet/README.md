# EtherWallet styling

This pack restyles the EtherOS wallet flow with the EtherWallet look.

Import file: `stylings/etherwallet/etherwallet.etheros-styling.json`

| EtherOS app | Title after import |
| --- | --- |
| `wallet` | EtherWallet |
| `uniswap` | EtherWallet Swap |
| `bridge` | EtherWallet Bridge |
| `privacy` | EtherWallet Guard |

The wallet window also shows Exact spend, Slippage lock, and Chain check.

Validate before import:

```bash
python3 scripts/validate_styling.py stylings/etherwallet/etherwallet.etheros-styling.json
```

The generated wallet art and the full EtherWallet overlay stay in `overlays/etherwallet/`. The walkthrough is `docs/etherwallet/GUIDE.md`. This JSON is the file EtherOS imports.
