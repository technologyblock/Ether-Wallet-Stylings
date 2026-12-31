# EtherWallet overlay

These files are the custom EtherWallet screens. EtherOS does not import them. The recorder mounts them on the live EtherOS page.

| File | Purpose |
| --- | --- |
| `overlay.js` | Home, Send, Receive, Swap, Bridge, Guard, review, sign, and done screens |
| `overlay.css` | Layout, colors, and motion |
| `icon.jpg`, `bg.jpg` | Wallet icon and background (not uploaded yet) |
| `eth.jpg`, `usdc.jpg`, `base.jpg` | Token art (not uploaded yet) |

The EtherOS import file for this pack is `etherwallet.etheros-styling/etherwallet.etheros-styling.json`.

Record the tutorial with:

```bash
export ETHEROS_MCP_TOKEN=your-session-token
python3 scripts/record/record_etherwallet.py
```
