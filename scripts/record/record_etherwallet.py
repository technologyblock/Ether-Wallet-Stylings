#!/usr/bin/env python3
"""Record a 9:16 EtherWallet tutorial on the live EtherOS mobile layout.

The session token is read from ETHEROS_MCP_TOKEN and is never printed.
"""

import base64
import json
import os
import re
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
ASSET = ROOT / "overlays" / "etherwallet"
OUT_DIR = Path(os.environ.get("ETHERWALLET_OUT", "/tmp/etherwallet/take"))
TOKEN = os.environ.get("ETHEROS_MCP_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("Set ETHEROS_MCP_TOKEN to a live EtherOS MCP session token.")

VIEW = {"width": 540, "height": 960}
UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
)
rpc = 1
marks = []
t0 = None


def mark(name):
    marks.append({"name": name, "t": round(time.time() - t0, 2)})
    print(f"[{marks[-1]['t']:6.2f}] {name}", flush=True)


def mcp(name, args=None):
    global rpc
    rpc += 1
    body = {"jsonrpc": "2.0", "id": rpc, "method": "tools/call", "params": {"name": name, "arguments": args or {}}}
    req = urllib.request.Request(
        "https://techblock.top/etheros/api/mcp",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {TOKEN}",
            "Origin": "https://techblock.top",
            "User-Agent": "Mozilla/5.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as r:
        data = json.loads(r.read().decode())
    result = data.get("result", {})
    text = result.get("content", [{}])[0].get("text", "")
    if result.get("isError"):
        raise RuntimeError(f"{name} failed: {text[:400]}")
    try:
        return json.loads(text)
    except Exception:
        return {"text": text}


def elements(app):
    return mcp("etheros_list_elements", {"appId": app}).get("elements", [])


def click_label(app, label, exact=False, pause=0.55):
    for el in elements(app):
        got = el.get("label") or ""
        if (got == label) if exact else (label.lower() in got.lower()):
            mcp("etheros_click", {"appId": app, "ref": el["ref"]})
            time.sleep(pause)
            return
    raise RuntimeError(f"No element labeled {label!r} in {app}")


def open_app(app):
    mcp("etheros_open_app", {"appId": app})
    time.sleep(0.8)


def confirm(page):
    page.wait_for_selector("text=Confirm & Sign Tx", timeout=15000)
    time.sleep(0.45)
    clicked = page.evaluate(
        """() => {
          const nodes = [...document.querySelectorAll('button, [role="button"]')];
          const btn = nodes.find((node) => (node.innerText || '').includes('Confirm & Sign Tx'));
          if (!btn) return false;
          btn.click();
          return true;
        }"""
    )
    if not clicked:
        raise RuntimeError("Confirm button missing")
    page.wait_for_selector("text=Confirm & Sign Tx", state="hidden", timeout=12000)
    time.sleep(1.2)


def body_text(page):
    return page.inner_text("body")


def scrape_home(page):
    open_app("wallet")
    time.sleep(0.35)
    try:
        click_label("wallet", "Tokens", exact=True, pause=0.4)
    except RuntimeError:
        pass
    lines = []
    for _ in range(10):
        lines = [ln.strip() for ln in body_text(page).splitlines() if ln.strip()]
        if any(ln.startswith("Ethereum:") and ln.endswith("ETH") for ln in lines):
            break
        time.sleep(0.3)
    eth_val = "0.00"
    usd_num = "0"
    liquid = "0"
    usdc_val = "0"
    base_val = "0.00"
    address = "0x"
    for i, ln in enumerate(lines):
        if ln == "Liquid Portfolio" and i + 1 < len(lines):
            liquid = lines[i + 1].lstrip("$")
            for prev in reversed(lines[max(0, i - 8) : i]):
                if prev.startswith("0x"):
                    address = prev if "..." in prev else prev[:6] + "..." + prev[-4:]
                    break
        if ln.startswith("Ethereum:") and ln.endswith("ETH"):
            eth_val = ln.split(":", 1)[1].replace("ETH", "").strip()
        if ln.startswith("Base:") and ln.endswith("ETH"):
            base_val = ln.split(":", 1)[1].replace("ETH", "").strip()
        if ln.startswith("USDC ·") and i + 1 < len(lines) and lines[i + 1].endswith(" USDC"):
            raw = lines[i + 1].split()[0].replace(",", "")
            try:
                usdc_val = f"{float(raw):,.2f}"
            except ValueError:
                usdc_val = lines[i + 1].split()[0]
        if ln.startswith("ETH · $") and i + 2 < len(lines) and lines[i + 1].endswith(" ETH") and lines[i + 2].startswith("$"):
            usd_num = lines[i + 2].lstrip("$")
    return {
        "eth": eth_val,
        "usd": usd_num,
        "liquid": liquid,
        "usdc": usdc_val,
        "baseEth": base_val,
        "address": address,
    }


def scrape_quote(page):
    open_app("uniswap")
    text = body_text(page)
    rate = re.search(r"1 ETH = ([0-9,.]+) USDC", text)
    impact = re.search(r"AMM Price Impact\s*(-?[0-9.]+%)", text)
    minimum = re.search(r"Minimum Received[^\n]*\n?([0-9,.]+) USDC", text)
    if not minimum:
        minimum = re.search(r"([0-9]+\.[0-9]+) USDC", text)
    buy = re.search(r"Buy \(Net after AMM Impact \+ 0\.30% LP Fee\)\s*Bal:\s*[0-9,.]+\s*([0-9]+\.[0-9]+)", text)
    # The buy amount is usually its own line after the buy label.
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    amount = None
    for i, ln in enumerate(lines):
        if ln.startswith("Buy (Net after"):
            for nxt in lines[i + 1 : i + 4]:
                if re.fullmatch(r"[0-9]+\.[0-9]+", nxt):
                    amount = nxt
                    break
    return {
        "rate": rate.group(1) if rate else "",
        "impact": impact.group(1) if impact else "",
        "quote": amount or (buy.group(1) if buy else ""),
        "minOut": minimum.group(1) if minimum else "",
    }


def data_url(path):
    raw = path.read_bytes()
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode()


def mount(page):
    page.add_style_tag(content=(ASSET / "overlay.css").read_text())
    page.evaluate((ASSET / "overlay.js").read_text())
    page.evaluate(
        "([icon, bg, eth, usdc, base]) => window.EtherWallet.mount({icon, bg, eth, usdc, base})",
        [
            data_url(ASSET / "icon.jpg"),
            data_url(ASSET / "bg.jpg"),
            data_url(ASSET / "eth.jpg"),
            data_url(ASSET / "usdc.jpg"),
            data_url(ASSET / "base.jpg"),
        ],
    )


def ew(page, partial):
    page.evaluate("(partial) => window.EtherWallet.set(partial)", partial)


def show(page, name):
    page.evaluate("(name) => window.EtherWallet.show(name)", name)


def real_send(page):
    open_app("wallet")
    click_label("wallet", "Send", exact=True)
    mcp("etheros_scroll", {"appId": "wallet", "deltaY": 900, "times": 3})
    time.sleep(0.3)
    click_label("wallet", "DeFi Trader (trader.crypto)", exact=True)
    page.wait_for_selector("text=Resolved", timeout=8000)
    typed = False
    for el in elements("wallet"):
        if el.get("tag") == "input" and not (el.get("label") or "").strip():
            mcp("etheros_type", {"appId": "wallet", "ref": el["ref"], "text": "0.05", "clear": True})
            typed = True
            break
    if not typed:
        raise RuntimeError("send amount field missing")
    mcp("etheros_scroll", {"appId": "wallet", "deltaY": 700, "times": 3})
    time.sleep(0.3)
    click_label("wallet", "Sign & Broadcast")
    confirm(page)


def real_swap(page):
    open_app("uniswap")
    click_label("uniswap", "0.5%", exact=True)
    time.sleep(0.4)
    click_label("uniswap", "Swap ETH for USDC")
    confirm(page)


def real_bridge(page):
    open_app("bridge")
    mcp("etheros_scroll", {"appId": "bridge", "deltaY": 800, "times": 2})
    typed = False
    for el in elements("bridge"):
        if (el.get("label") or "") == "0.00" or (el.get("tag") == "input" and "0.00" in (el.get("label") or "")):
            mcp("etheros_type", {"appId": "bridge", "ref": el["ref"], "text": "0.25", "clear": True})
            typed = True
            break
    if not typed:
        for el in elements("bridge"):
            if el.get("tag") == "input":
                mcp("etheros_type", {"appId": "bridge", "ref": el["ref"], "text": "0.25", "clear": True})
                typed = True
                break
    if not typed:
        raise RuntimeError("bridge amount field missing")
    time.sleep(0.4)
    click_label("bridge", "Bridge ETH to Base")
    confirm(page)


def real_revoke(page):
    open_app("privacy")
    click_label("privacy", "Token Approvals")
    mcp("etheros_scroll", {"appId": "privacy", "deltaY": 620, "times": 2})
    time.sleep(0.3)
    click_label("privacy", "Revoke Allowance")
    confirm(page)


def switch_account(page, label):
    open_app("wallet")
    click_label("wallet", label)
    time.sleep(0.6)


def main():
    global t0
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage", "--hide-scrollbars"])
        context = browser.new_context(
            viewport=VIEW,
            record_video_dir=str(OUT_DIR),
            record_video_size=VIEW,
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
            user_agent=UA,
        )
        page = context.new_page()
        t0 = time.time()
        mark("open")
        page.goto(f"https://techblock.top/etheros/#mcpToken={TOKEN}", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("button:has-text('Turn On')", timeout=30000)
        time.sleep(2.4)
        mark("boot")
        page.locator("button:has-text('Turn On')").click()
        page.wait_for_selector("button:has-text('Generate Demo Phrase')", timeout=20000)
        time.sleep(1.6)
        mark("enclave")
        page.locator("button:has-text('Generate Demo Phrase')").click()
        time.sleep(1.2)
        page.locator("button:has-text('Derive EVM Accounts')").click()
        page.wait_for_selector("button:has-text('Sign In as OS Wallet')", timeout=20000)
        time.sleep(1.6)
        mark("wallets")
        page.locator("button:has-text('Sign In as OS Wallet')").click()
        time.sleep(2.0)
        mark("signed-in")

        home = scrape_home(page)
        quote = scrape_quote(page)
        mount(page)
        ew(page, {**home, "account": "OS Wallet", "domain": "vault.eth", "chain": "Ethereum"})
        if quote["quote"]:
            ew(page, {"quote": quote["quote"], "minOut": quote["minOut"] or quote["quote"], "rate": quote["rate"], "impact": quote["impact"]})
        time.sleep(3.2)
        mark("wallet-open")

        page.locator("[data-ew='account']").click()
        switch_account(page, "DeFi Trader")
        trader = scrape_home(page)
        ew(page, {**trader, "account": "DeFi Trader", "domain": "trader.crypto", "chain": "Ethereum"})
        time.sleep(2.4)
        page.locator("[data-ew='account']").click()
        switch_account(page, "OS Wallet")
        home = scrape_home(page)
        ew(page, {**home, "account": "OS Wallet", "domain": "vault.eth", "chain": "Ethereum"})
        time.sleep(1.6)
        page.locator("[data-ew='chain']").click()
        ew(page, {"chain": "Base", "usd": "Separate Base balance"})
        time.sleep(2.0)
        page.locator("[data-ew='chain']").click()
        ew(page, {"chain": "Ethereum", "usd": home["usd"]})
        time.sleep(1.4)
        mark("home-checked")

        page.locator("[data-ew='opt-exact']").click()
        time.sleep(2.2)
        show(page, "home")
        time.sleep(0.4)
        page.locator("[data-ew='opt-slip']").click()
        time.sleep(2.0)
        show(page, "home")
        time.sleep(0.4)
        page.locator("[data-ew='opt-chain']").click()
        time.sleep(2.0)
        show(page, "home")
        time.sleep(0.5)

        page.locator("[data-ew='receive']").click()
        time.sleep(2.6)
        show(page, "home")
        time.sleep(0.6)

        mark("send-open")
        page.locator("[data-ew='send']").click()
        time.sleep(0.5)
        page.locator("[data-ew='send-to']").click()
        page.locator("[data-ew='send-to']").fill("")
        page.locator("[data-ew='send-to']").type("trader.crypto", delay=70)
        time.sleep(0.4)
        page.locator("[data-ew='send-amount']").click()
        page.locator("[data-ew='send-amount']").type("0.05", delay=90)
        time.sleep(1.6)
        page.locator("[data-ew='send-review']").click()
        time.sleep(3.2)
        mark("send-review")
        page.locator("[data-ew='confirm']").click()
        page.evaluate("window.EtherWallet.sign('Signing the transfer on this device')")
        real_send(page)
        home = scrape_home(page)
        ew(page, home)
        page.evaluate("window.EtherWallet.done('Sent', '0.05 ETH moved to trader.crypto. A send does not open a token approval.')")
        ew(page, {"activity": "Sent 0.05 ETH to trader.crypto.", "activityCount": "1 action"})
        time.sleep(2.8)
        show(page, "home")
        time.sleep(1.2)
        mark("send-done")

        mark("swap-open")
        quote = scrape_quote(page)
        page.locator("[data-ew='swap']").click()
        if quote["quote"]:
            ew(page, {"quote": quote["quote"], "minOut": quote["minOut"] or quote["quote"], "rate": quote["rate"], "impact": quote["impact"]})
        time.sleep(1.4)
        page.locator("[data-ew='slip'][data-slip='0.1']").click()
        time.sleep(1.3)
        page.locator("[data-ew='slip'][data-slip='0.5']").click()
        time.sleep(2.2)
        mark("swap-quoted")
        page.locator("[data-ew='swap-review']").click()
        time.sleep(3.4)
        mark("swap-review")
        page.locator("[data-ew='confirm']").click()
        page.evaluate("window.EtherWallet.sign('Signing the swap on this device')")
        real_swap(page)
        home = scrape_home(page)
        ew(page, home)
        detail = f"Received about {quote['quote']} USDC. The minimum received stayed locked for this swap."
        page.evaluate("(detail) => window.EtherWallet.done('Swapped', detail)", detail)
        ew(page, {"activity": "Swapped 0.5 ETH for USDC with the minimum received locked.", "activityCount": "2 actions"})
        time.sleep(2.8)
        show(page, "home")
        time.sleep(1.2)
        mark("swap-done")

        mark("bridge-open")
        page.locator("[data-ew='bridge']").click()
        time.sleep(3.4)
        page.locator("[data-ew='bridge-review']").click()
        time.sleep(3.2)
        mark("bridge-review")
        page.locator("[data-ew='confirm']").click()
        page.evaluate("window.EtherWallet.sign('Signing the bridge on this device')")
        real_bridge(page)
        home = scrape_home(page)
        ew(page, home)
        page.evaluate("window.EtherWallet.done('Bridged', '0.25 ETH left Ethereum. The Base balance is a separate account balance.')")
        ew(page, {"activity": "Bridged 0.25 ETH from Ethereum to Base.", "activityCount": "3 actions"})
        time.sleep(2.8)
        show(page, "home")
        time.sleep(1.2)
        mark("bridge-done")

        mark("guard-open")
        page.locator("[data-ew='guard']").click()
        time.sleep(4.6)
        mark("approvals-shown")
        page.locator("[data-ew='revoke']").click()
        time.sleep(3.2)
        mark("revoke-review")
        page.locator("[data-ew='confirm']").click()
        page.evaluate("window.EtherWallet.sign('Revoking the unlimited approval')")
        real_revoke(page)
        ew(page, {"approvals": [
            {"id": "aave", "name": "Aave V3", "asset": "USDC", "cap": "2,500", "risk": False},
            {"id": "sea", "name": "OpenSea", "asset": "WETH", "cap": "1.50", "risk": False},
        ]})
        page.evaluate("window.EtherWallet.done('Revoked', 'The unlimited Uniswap allowance is back to zero. Scoped caps are still in place.')")
        ew(page, {"activity": "Revoked the unlimited Uniswap USDC approval.", "activityCount": "4 actions"})
        time.sleep(2.8)
        show(page, "guard")
        time.sleep(2.6)
        show(page, "home")
        time.sleep(3.2)
        mark("finale")
        time.sleep(1.6)
        mark("end")

        video = page.video
        context.close()
        browser.close()
        if video:
            dest = OUT_DIR / "etherwallet-take.webm"
            os.replace(video.path(), dest)
            print("video", dest, flush=True)
    (OUT_DIR / "timeline.json").write_text(json.dumps(marks, indent=2))


if __name__ == "__main__":
    main()
