# EtherWallet

EtherWallet is a futuristic mobile Web3 wallet built for the live EtherOS layout at [https://techblock.top/etheros/](https://techblock.top/etheros/).

It has its own controls, token art, review screens, and safety checks. The tutorial drives those controls while the live EtherOS session performs the underlying send, swap, bridge, and revoke.

The full walkthrough is in [GUIDE.md](GUIDE.md).

This GitHub copy includes the styling packs, the EtherWallet overlay source, the guides, and the recorders. The wallet artwork (`etherwallet/icon.jpg`, `bg.jpg`, `eth.jpg`, `usdc.jpg`, `base.jpg`) and the tutorial video (`docs/etherwallet-tutorial.mp4`) are not in this repository yet. The styling JSON does not need those files.

## What is in this repository

| Path | Purpose |
| --- | --- |
| `etherwallet/overlay.js` | EtherWallet interface: home, Send, Receive, Swap, Bridge, Guard, review, sign, and done screens |
| `etherwallet/overlay.css` | EtherWallet layout, colors, and motion |
| `etherwallet/icon.jpg`, `bg.jpg`, `eth.jpg`, `usdc.jpg`, `base.jpg` | Generated wallet icon, background, and token art. Not uploaded to this GitHub copy yet |
| `stylings/` | EtherOS styling packs. EtherWallet is the first pack; add more beside it |
| `stylings/etherwallet/etherwallet.etheros-styling.json` | EtherOS styling file you can import |
| `scripts/validate_styling.py` | Checks a styling file before import |
| `scripts/record_etherwallet.py` | Records the live 9:16 EtherWallet tutorial |
| `docs/etherwallet-tutorial.mp4` | Finished 1080x1920 tutorial with narration and a light music bed. Not uploaded to this GitHub copy yet |
| `scripts/record_mobile.py`, `scripts/record_promo.py` | Earlier EtherOS design recorders |

## Tutorial

The tutorial is a vertical 9:16 clip, about 2 minutes 47 seconds.

It shows:

- EtherWallet home, with live Ether, USDC, and Base balances
- Account and network switching
- Send, Receive, Swap, Bridge, and Guard
- Exact spend, slippage lock, and chain check
- A 0.05 ETH send to `trader.crypto`
- A 0.5 ETH to USDC swap with a locked minimum received
- A 0.25 ETH bridge from Ethereum to Base
- Unlimited versus scoped token approvals, and a revoke that sets the unlimited Uniswap allowance back to zero

The care note stays on screen: approve only the tokens and amount this action needs. An unlimited approval can spend more than one trade and stays open afterward.

## Import the styling file

`stylings/etherwallet/etherwallet.etheros-styling.json` uses the EtherOS `etheros-styling-v1` format. More EtherOS looks belong in `stylings/`, one folder per pack. The steps for adding a pack are in [stylings/README.md](stylings/README.md).

1. Open [https://techblock.top/etheros/](https://techblock.top/etheros/) and boot with a generated demonstration phrase.
2. Open **MCP & Tutorials**.
3. Open the **App & Element Designer** tab.
4. Click **Import Styling** and choose `stylings/etherwallet/etherwallet.etheros-styling.json`.

The import restyles these EtherOS windows:

- MetaVault Wallet becomes **EtherWallet**
- Uniswap becomes **EtherWallet Swap**
- Bridge becomes **EtherWallet Bridge**
- Privacy Vault becomes **EtherWallet Guard**

Each window gets the EtherWallet accent, a dark surface, a safety banner, and the matching option chips. EtherOS styling files restyle the native windows. The generated wallet artwork and the full EtherWallet overlay live in `etherwallet/` and are applied by the recorder.

## Record the tutorial

The recorder needs a live EtherOS MCP session token. Keep that token in the environment. Do not commit it.

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
export ETHEROS_MCP_TOKEN=your-session-token
python3 scripts/record_etherwallet.py
```

The recorder writes the take and `timeline.json` under `/tmp/etherwallet/take` unless `ETHERWALLET_OUT` is set. The recording viewport is 540x960 so EtherOS stays in the mobile layout. Scale that take to 1080x1920 for a 9:16 master.

Use only a generated demonstration phrase. Do not enter a seed or private key that holds real assets. If you publish a recording, blur the demonstration phrase while that screen is visible.

## Safety

- Use a generated demonstration phrase for every recording and import check.
- Approve only the tokens and amount the current action needs.
- Treat an unlimited approval as an open spend permission until it is revoked.
- Confirm the destination chain before a bridge. Ether on Ethereum and Ether on Base are separate balances.
- Keep MCP session tokens out of git, screenshots, and chat.
