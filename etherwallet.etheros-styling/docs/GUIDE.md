# EtherWallet guide

This guide covers the EtherWallet interface, the EtherOS styling import, the live operations, and how to record the tutorial.

EtherOS runs at [https://techblock.top/etheros/](https://techblock.top/etheros/).

## 1. Boot a demonstration session

1. Open EtherOS and press **Turn On**.
2. Click **Generate Demo Phrase**.
3. Click **Derive EVM Accounts**.
4. Sign in as **OS Wallet**.

Use a generated demonstration phrase for this guide. A phrase or private key that holds real assets does not belong in a recording, a screenshot, or this repository.

On a narrow screen, EtherOS uses the mobile layout. The tutorial recorder uses a 540x960 viewport for that layout.

## 2. Import the EtherWallet styling

The file to import is `etherwallet.etheros-styling/etherwallet.etheros-styling.json`. Other EtherOS looks live in their own top-level folders in this repository. See [README.md](../../README.md) to add one.

1. Open **MCP & Tutorials** from the desktop or the mobile dock.
2. Open **App & Element Designer**.
3. Click **Import Styling**.
4. Choose `etherwallet.etheros-styling/etherwallet.etheros-styling.json`.
5. EtherOS merges the file and reports that the styling file was imported.

Then open these windows and confirm the new titles:

| EtherOS app | Title after import | What the import adds |
| --- | --- | --- |
| MetaVault Wallet | EtherWallet | Permission banner, Exact spend, Slippage lock, Chain check |
| Uniswap | EtherWallet Swap | Slippage-lock banner and minimum-received note |
| Bridge | EtherWallet Bridge | Chain-check banner and destination note |
| Privacy Vault | EtherWallet Guard | Unlimited-approval banner and revoke note |

The styling file sets:

- Accent `#0E7490`
- Soft corners
- Comfortable density
- Obsidian or midnight surfaces
- Cyan header bars and card borders
- Safety banners and option chips

Import again whenever you want that look back. **Download Styling File** in the same designer tab exports the current EtherOS window styles if you want to keep a copy.

## 3. Use the EtherWallet overlay

The recorder mounts the full EtherWallet interface from `etherwallet.etheros-styling/overlays/overlay.js` and `etherwallet.etheros-styling/overlays/overlay.css`, with the generated art in the same folder.

Home shows:

- Account and network chips
- Available Ether balance, dollar value, portfolio, USDC, and Base ETH
- Send, Receive, Swap, Bridge, and Guard
- Exact spend, Slippage lock, and Chain check
- Token rows and session activity

Every value-moving action opens a review before it is signed.

### Receive

Open **Receive**. Share only the address for the chain you intend to receive on. The screen shows the account name, the shortened address, and the active chain.

### Send

Open **Send**.

1. Enter the recipient. The tutorial uses `trader.crypto`.
2. Enter the amount. The tutorial sends `0.05` ETH.
3. Review the recipient, amount, and network.
4. Sign the transfer.

A send moves value. It does not approve a contract to spend tokens. After a signed send, the Ether balance falls by the amount sent.

### Swap

Open **Swap**.

1. The tutorial sells `0.5` ETH for USDC.
2. The quote shows the live rate, price impact, and minimum received.
3. Slippage choices are `0.1%`, `0.5%`, and `1.0%`. Changing slippage recomputes the minimum from the live quote.
4. Review the minimum received, then sign.

Slippage lock keeps a minimum. If the fill would land below that minimum, the swap should fail instead of taking a worse price.

### Bridge

Open **Bridge**.

1. The tutorial bridges `0.25` ETH from Ethereum to Base.
2. Read the chain check before signing.
3. After the bridge, the Base ETH balance rises and the Ethereum balance falls.

Ether on Ethereum and Ether on Base are separate balances. Confirm the destination chain before you sign.

### Guard

Open **Guard**.

The tutorial session starts with:

- Uniswap Router, USDC, unlimited
- Aave V3, USDC, scoped to 2,500
- OpenSea, WETH, scoped to 1.50

Revoke the unlimited Uniswap allowance. After the revoke, that unlimited row is gone and the scoped caps remain.

An unlimited approval can spend more than the current trade and stays open afterward. A scoped cap limits what that contract can take. Revoking sets the allowance back to zero.

## 4. Safety checks on the home screen

**Exact spend** opens Guard. Approve only the tokens and amount this action needs.

**Slippage lock** opens Swap. Keep a minimum received before you sign.

**Chain check** opens Bridge. Confirm the destination network before funds leave the current chain.

## 5. Record the tutorial

Install the recorder dependencies:

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
```

Create a live EtherOS MCP session, then export the token only in your shell:

```bash
export ETHEROS_MCP_TOKEN=your-session-token
export ETHERWALLET_OUT=/tmp/etherwallet/take
python3 scripts/record/record_etherwallet.py
```

The recorder:

1. Boots EtherOS and attaches the MCP session.
2. Signs in with a generated demonstration phrase.
3. Reads live balances from the wallet.
4. Mounts EtherWallet.
5. Switches account and chain.
6. Opens Receive, then performs the send, swap, bridge, and revoke on the live session.
7. Writes `etherwallet-take.webm` and `timeline.json`.

The take is 540x960. Scale it to 1080x1920 for the published 9:16 master.

The finished tutorial is `etherwallet.etheros-styling/docs/tutorial.mp4` (not uploaded to this GitHub copy yet). It runs about 167 seconds, with narration and a light music bed. The demonstration phrase is blurred while that screen is visible.

Revoke the MCP session when the recording is finished. Do not save the session token in the repository.

## 6. Repository map

```text
etherwallet.etheros-styling/
  README.md                          Pack overview
  etherwallet.etheros-styling.json   EtherWallet import file
  overlays/
    overlay.js                       EtherWallet screens and controls
    overlay.css                      EtherWallet overlay styling
    icon.jpg, bg.jpg                 Wallet icon and background (not uploaded yet)
    eth.jpg, usdc.jpg, base.jpg      Token art (not uploaded yet)
  docs/
    GUIDE.md                         This guide
    tutorial.mp4                     Finished tutorial (not uploaded yet)
techblock-domains.etheros-styling/
  README.md                          Pack overview
  techblock-domains.etheros-styling.json
_template/                           Starter pack to copy
catalog.json                         List of styling packs
scripts/
  validate_styling.py                Checks a styling file before import
  record/
    record_etherwallet.py            Live EtherWallet tutorial recorder
    record_mobile.py                 Earlier mobile wallet recorder
    record_promo.py                  Earlier EtherOS design promo recorder
README.md                            Repository index
```

## 7. Troubleshooting

**Import Styling rejects the file.** Run `python3 scripts/validate_styling.py` on the JSON, and confirm its `format` is `etheros-styling-v1`. EtherOS accepts that format only, and the file must stay under 500 KB.

**The imported windows still show the original EtherOS controls.** That is expected. The styling file restyles the native windows. The full EtherWallet overlay is mounted by the recorder from `overlay.js` and `overlay.css`.

**The recorder stops immediately.** Set `ETHEROS_MCP_TOKEN` to a live session token from MCP & Tutorials. The token is read from the environment and is not written into the take.

**Balances do not change after send, swap, or bridge.** The live confirmation is the EtherOS **Confirm & Sign Tx** dialog. The recorder completes that dialog on the live session, then reads the wallet Tokens view again.

**A name does not resolve.** The tutorial sends to `trader.crypto`, which resolves in the demonstration session.

**The published clip shows a readable phrase.** Blur the phrase field for the time it is on screen, and stop the blur before the wallet picker appears.
