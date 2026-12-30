#!/usr/bin/env python3
"""Record a live 9:16 EtherOS mobile wallet walkthrough. Never prints the session token."""

import json
import os
import time
import urllib.request
from playwright.sync_api import sync_playwright

OUT_DIR = os.environ.get("ETHEROS_MOBILE_OUT", "/tmp/etheros-mobile/take")
LOG_PATH = os.path.join(OUT_DIR, "timeline.json")
VIEW = {"width": 540, "height": 960}
TOKEN = os.environ.get("ETHEROS_MCP_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("Set ETHEROS_MCP_TOKEN to a live EtherOS MCP session token.")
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


def find_el(app, label, exact=False):
    for el in elements(app):
        got = el.get("label") or ""
        if exact and got == label:
            return el
        if not exact and label.lower() in got.lower():
            return el
    raise RuntimeError(f"No element labeled {label!r} in {app}")


def click_label(app, label, exact=False, pause=0.7):
    el = find_el(app, label, exact=exact)
    mcp("etheros_click", {"appId": app, "ref": el["ref"]})
    time.sleep(pause)
    return el


def type_label(app, label, text, clear=True):
    el = find_el(app, label)
    mcp("etheros_type", {"appId": app, "ref": el["ref"], "text": text, "clear": clear})
    time.sleep(0.45)


def scroll(app, dy=700, times=2):
    mcp("etheros_scroll", {"appId": app, "deltaY": dy, "times": times})
    time.sleep(0.45)


def confirm(page):
    page.wait_for_selector("text=Confirm & Sign Tx", timeout=12000)
    time.sleep(2.4)
    page.get_by_text("Confirm & Sign Tx").click()
    time.sleep(1.5)


def human_click(page, locator):
    box = locator.bounding_box()
    if not box:
        locator.click()
        return
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, steps=16)
    time.sleep(0.2)
    page.mouse.down()
    time.sleep(0.07)
    page.mouse.up()


def hold_until(seconds_from_mark, started):
    remain = seconds_from_mark - (time.time() - started)
    if remain > 0:
        time.sleep(remain)


def main():
    global t0
    os.makedirs(OUT_DIR, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage", "--hide-scrollbars"])
        context = browser.new_context(
            viewport=VIEW,
            record_video_dir=OUT_DIR,
            record_video_size=VIEW,
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
        )
        page = context.new_page()
        t0 = time.time()
        mark("open")
        page.goto(f"https://techblock.top/etheros/#mcpToken={TOKEN}", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("button:has-text('Turn On')", timeout=30000)
        time.sleep(3.2)
        mark("boot")
        human_click(page, page.locator("button:has-text('Turn On')"))
        page.wait_for_selector("button:has-text('Generate Demo Phrase')", timeout=20000)
        time.sleep(2.4)
        mark("enclave")
        human_click(page, page.locator("button:has-text('Generate Demo Phrase')"))
        time.sleep(1.6)
        human_click(page, page.locator("button:has-text('Derive EVM Accounts')"))
        page.wait_for_selector("button:has-text('Sign In as OS Wallet')", timeout=20000)
        time.sleep(2.2)
        mark("wallets")
        human_click(page, page.locator("button:has-text('Sign In as OS Wallet')"))
        time.sleep(3.4)
        mark("home")

        mcp("etheros_open_app", {"appId": "mcp"})
        page.wait_for_selector("text=External agent connected", timeout=15000)
        time.sleep(3.2)
        mark("mcp")
        click_label("mcp", "Close", exact=False)
        time.sleep(0.6)

        mark("wallet-open")
        mcp("etheros_open_app", {"appId": "wallet"})
        time.sleep(1.8)
        mcp("etheros_design_app", {
            "appId": "wallet",
            "customTitle": "Northline Wallet",
            "accentHex": "#2DD4BF",
            "surfaceTone": "midnight",
            "cornerRadius": "soft",
            "density": "comfortable",
            "bannerText": "Approve only the amount this trade needs.",
        })
        time.sleep(1.1)
        mcp("etheros_customize_element", {
            "appId": "wallet",
            "customElement": {
                "id": "care-badge",
                "kind": "badge",
                "text": "Exact approval",
                "styles": {
                    "background-color": "#2dd4bf",
                    "color": "#042f2e",
                    "padding": "4px 10px",
                    "border-radius": "999px",
                },
            },
        })
        time.sleep(0.6)
        mcp("etheros_customize_element", {
            "appId": "wallet",
            "customElement": {
                "id": "care-note",
                "kind": "note",
                "text": "Unlimited approvals stay open after the swap. Revoke what you no longer use.",
                "styles": {
                    "background-color": "#134e4a",
                    "color": "#ccfbf1",
                    "padding": "10px",
                    "border-radius": "12px",
                },
            },
        })
        time.sleep(3.4)
        mark("wallet-designed")

        click_label("wallet", "DeFi Trader")
        time.sleep(1.3)
        click_label("wallet", "OS Wallet", exact=False)
        time.sleep(1.0)
        click_label("wallet", "Base (8453)")
        time.sleep(1.4)
        click_label("wallet", "Ethereum Mainnet (1)")
        time.sleep(1.1)
        click_label("wallet", "QR Receive")
        time.sleep(2.2)
        click_label("wallet", "Close QR card", exact=True)
        time.sleep(0.6)
        mark("wallet-checked")

        click_label("wallet", "Send", exact=True)
        time.sleep(0.5)
        scroll("wallet", 900, 3)
        time.sleep(0.6)
        click_label("wallet", "DeFi Trader (trader.crypto)", exact=True)
        page.wait_for_selector("text=Resolved", timeout=8000)
        time.sleep(1.0)
        typed = False
        for el in elements("wallet"):
            if el.get("tag") == "input" and not (el.get("label") or "").strip():
                mcp("etheros_type", {"appId": "wallet", "ref": el["ref"], "text": "0.05", "clear": True})
                typed = True
                break
        if not typed:
            raise RuntimeError("send amount field missing")
        time.sleep(0.8)
        scroll("wallet", 700, 3)
        time.sleep(1.6)
        mark("send-ready")
        click_label("wallet", "Sign & Broadcast")
        confirm(page)
        time.sleep(1.6)
        mark("send-done")

        mark("swap-open")
        mcp("etheros_open_app", {"appId": "uniswap"})
        time.sleep(1.0)
        mcp("etheros_design_app", {
            "appId": "uniswap",
            "customTitle": "Northline Swap",
            "accentHex": "#FB7185",
            "surfaceTone": "obsidian",
            "cornerRadius": "rounded",
            "density": "comfortable",
            "bannerText": "Check slippage and the minimum you will receive.",
        })
        time.sleep(1.2)
        click_label("uniswap", "0.1%", exact=True)
        time.sleep(1.5)
        click_label("uniswap", "0.5%", exact=True)
        time.sleep(2.6)
        mark("swap-quoted")
        click_label("uniswap", "Swap ETH for USDC")
        mark("swap-confirm")
        confirm(page)
        time.sleep(2.4)
        mark("swap-done")

        mark("bridge-open")
        mcp("etheros_open_app", {"appId": "bridge"})
        time.sleep(1.0)
        mcp("etheros_design_app", {
            "appId": "bridge",
            "customTitle": "Northline Bridge",
            "accentHex": "#60A5FA",
            "surfaceTone": "midnight",
            "cornerRadius": "soft",
            "density": "comfortable",
            "bannerText": "Confirm the destination chain before you bridge.",
        })
        time.sleep(2.2)
        scroll("bridge", 800, 3)
        type_label("bridge", "0.00", "0.25")
        time.sleep(0.6)
        scroll("bridge", 400, 1)
        time.sleep(1.6)
        mark("bridge-ready")
        click_label("bridge", "Bridge ETH to Base")
        mark("bridge-confirm")
        confirm(page)
        time.sleep(2.2)
        mark("bridge-done")

        mark("permissions")
        mcp("etheros_open_app", {"appId": "privacy"})
        time.sleep(0.8)
        mcp("etheros_design_app", {
            "appId": "privacy",
            "customTitle": "Permission Desk",
            "accentHex": "#F59E0B",
            "surfaceTone": "obsidian",
            "cornerRadius": "rounded",
            "density": "comfortable",
            "bannerText": "Unlimited approvals can spend more than this trade.",
        })
        click_label("privacy", "Token Approvals")
        time.sleep(0.4)
        scroll("privacy", 620, 2)
        time.sleep(4.2)
        mark("approvals-shown")
        click_label("privacy", "Revoke Allowance")
        mark("revoke-confirm")
        confirm(page)
        time.sleep(2.6)
        mark("revoke-done")

        mark("sign-open")
        mcp("etheros_open_app", {"appId": "wallet"})
        time.sleep(0.7)
        click_label("wallet", "Sign & Verify", exact=True)
        time.sleep(0.4)
        scroll("wallet", 800, 3)
        type_label("wallet", "I verify ownership", "Northline check: I am signing only this session message.")
        time.sleep(1.6)
        click_label("wallet", "Sign with OS Wallet", exact=True)
        time.sleep(1.0)
        if page.get_by_text("Confirm & Sign Tx").count():
            confirm(page)
        time.sleep(2.2)
        mark("sign-done")

        mcp("etheros_open_app", {"appId": "wallet"})
        time.sleep(0.5)
        click_label("wallet", "Tokens", exact=True)
        time.sleep(0.4)
        scroll("wallet", -900, 2)
        time.sleep(4.0)
        mark("finale")
        time.sleep(2.0)
        mark("end")

        video = page.video
        context.close()
        browser.close()
        if video:
            src = video.path()
            dest = os.path.join(OUT_DIR, "mobile-take.webm")
            os.replace(src, dest)
            print("video", dest, flush=True)
    with open(LOG_PATH, "w") as f:
        json.dump(marks, f, indent=2)


if __name__ == "__main__":
    main()
