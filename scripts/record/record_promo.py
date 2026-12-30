#!/usr/bin/env python3
"""Record a live EtherOS MCP design demo. Never prints the session token."""

import json
import os
import time
import urllib.request
from playwright.sync_api import sync_playwright

OUT_DIR = os.environ.get("ETHEROS_PROMO_OUT", "/tmp/etheros-promo/take")
LOG_PATH = os.path.join(OUT_DIR, "timeline.json")
VIEW = {"width": 1600, "height": 900}

token = os.environ.get("ETHEROS_MCP_TOKEN", "").strip()
if not token:
    raise SystemExit("Set ETHEROS_MCP_TOKEN to a live EtherOS MCP session token.")
os.makedirs(OUT_DIR, exist_ok=True)
rpc = 1
marks = []
t0 = None


def mark(name):
    marks.append({"name": name, "t": round(time.time() - t0, 2)})
    print(f"[{marks[-1]['t']:6.2f}] {name}", flush=True)


def mcp(name, args=None):
    global rpc
    rpc += 1
    body = {
        "jsonrpc": "2.0",
        "id": rpc,
        "method": "tools/call",
        "params": {"name": name, "arguments": args or {}},
    }
    req = urllib.request.Request(
        "https://techblock.top/etheros/api/mcp",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
            "Origin": "https://techblock.top",
            "User-Agent": "Mozilla/5.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as r:
        data = json.loads(r.read().decode())
    text = data.get("result", {}).get("content", [{}])[0].get("text", "")
    err = bool(data.get("result", {}).get("isError"))
    if err:
        raise RuntimeError(f"{name} failed: {text[:400]}")
    return text


def mcp_json(name, args=None):
    return json.loads(mcp(name, args))


def elements(app_id):
    return mcp_json("etheros_list_elements", {"appId": app_id}).get("elements", [])


def find_el(app_id, label, exact=False):
    for el in elements(app_id):
        got = el.get("label") or ""
        if exact and got == label:
            return el
        if not exact and label.lower() in got.lower():
            return el
    raise RuntimeError(f"No element labeled {label!r} in {app_id}")


def click_label(app_id, label, exact=False, pause=0.55):
    el = find_el(app_id, label, exact=exact)
    mcp("etheros_click", {"appId": app_id, "ref": el["ref"]})
    time.sleep(pause)
    return el


def type_label(app_id, label, text, clear=True):
    el = find_el(app_id, label)
    mcp(
        "etheros_type",
        {"appId": app_id, "ref": el["ref"], "text": text, "clear": clear},
    )
    time.sleep(0.45)


def pause(seconds):
    time.sleep(seconds)


CURSOR_JS = """
(() => {
  if (window.__etherCursor) return;
  window.__etherCursor = true;
  const dot = document.createElement('div');
  dot.id = 'ether-promo-cursor';
  Object.assign(dot.style, {
    position: 'fixed', width: '18px', height: '18px', borderRadius: '50%',
    border: '2px solid #f4d48a', background: 'rgba(232,168,56,0.35)',
    pointerEvents: 'none', zIndex: '2147483647', transform: 'translate(-50%, -50%)',
    left: '-40px', top: '-40px', boxShadow: '0 0 0 4px rgba(232,168,56,0.15)'
  });
  const mount = () => { if (document.body && !document.getElementById('ether-promo-cursor')) document.body.appendChild(dot); };
  mount();
  document.addEventListener('mousemove', (e) => {
    mount();
    dot.style.left = e.clientX + 'px';
    dot.style.top = e.clientY + 'px';
  }, true);
})();
"""


SPEC = {
    "version": 1,
    "id": "aurora-board",
    "title": "Aurora Launch Board",
    "icon": {"text": "AL", "tone": "amber"},
    "window": {"width": 980, "height": 640},
    "theme": {
        "accentHex": "#E8A838",
        "surfaceTone": "warm-paper",
        "cornerRadius": "soft",
        "density": "comfortable",
    },
    "startView": "home",
    "data": {
        "collections": {
            "launches": {
                "initial": [
                    {"id": "l1", "title": "Harbor Wallet", "owner": "Maya", "status": "Design", "badge": "UI"},
                    {"id": "l2", "title": "Northstar Domain", "owner": "Ivo", "status": "Review", "badge": "Name"},
                    {"id": "l3", "title": "Lumen Notes", "owner": "Sera", "status": "Ship", "badge": "App"},
                ]
            }
        }
    },
    "views": {
        "home": {
            "type": "columns",
            "children": [{"view": "stats", "weight": 1}, {"view": "board", "weight": 2}],
        },
        "stats": {
            "type": "cards",
            "items": [
                {"label": "Open briefs", "value": 3, "sub": "This session", "tone": "amber"},
                {"label": "Ready to ship", "value": 1, "sub": "Lumen Notes", "tone": "emerald"},
                {"label": "Designed by MCP", "value": "Live", "sub": "EtherOS tab", "tone": "indigo"},
            ],
        },
        "board": {
            "type": "tiles",
            "collection": "launches",
            "selection": "single",
            "item": {"title": "title", "subtitle": "owner", "badge": "badge", "size": "status"},
            "toolbar": [
                {"action": "addBrief", "label": "New brief"},
                {"action": "openDetail", "label": "Open selected"},
            ],
            "emptyText": "No launches yet",
        },
        "brief": {
            "type": "form",
            "title": "New launch brief",
            "fields": [
                {"key": "title", "label": "Title", "type": "text", "required": True, "placeholder": "Name the launch"},
                {"key": "owner", "label": "Owner", "type": "text", "placeholder": "Who owns it"},
                {"key": "status", "label": "Status", "type": "select", "options": ["Design", "Review", "Ship"], "defaultValue": "Design"},
            ],
            "submit": {"action": "saveBrief", "label": "Add to board"},
        },
        "detail": {
            "type": "detail",
            "collection": "launches",
            "fields": [
                {"key": "title", "label": "Title"},
                {"key": "owner", "label": "Owner"},
                {"key": "status", "label": "Status", "type": "badge"},
            ],
            "actions": [{"action": "backHome", "label": "Back to board"}],
            "emptyText": "Select a launch",
        },
    },
    "actions": {
        "addBrief": {"label": "New brief", "steps": [{"type": "switchView", "view": "brief"}]},
        "saveBrief": {
            "label": "Add to board",
            "steps": [
                {
                    "type": "create",
                    "collection": "launches",
                    "records": [
                        {
                            "id": "l4",
                            "title": "{{form.title}}",
                            "owner": "{{form.owner}}",
                            "status": "{{form.status}}",
                            "badge": "New",
                        }
                    ],
                },
                {"type": "toast", "text": "Brief added to the board"},
                {"type": "switchView", "view": "home"},
            ],
        },
        "openDetail": {
            "label": "Open selected",
            "requiresSelection": True,
            "steps": [{"type": "switchView", "view": "detail"}],
        },
        "backHome": {"label": "Back to board", "steps": [{"type": "switchView", "view": "home"}]},
    },
}


def human_click(page, locator):
    box = locator.bounding_box()
    if not box:
        locator.click()
        return
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, steps=18)
    pause(0.25)
    page.mouse.down()
    pause(0.08)
    page.mouse.up()


def main():
    global t0
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--hide-scrollbars"],
        )
        context = browser.new_context(
            viewport=VIEW,
            record_video_dir=OUT_DIR,
            record_video_size=VIEW,
            device_scale_factor=1,
        )
        context.add_init_script(CURSOR_JS)
        page = context.new_page()
        t0 = time.time()
        mark("open")
        page.goto(
            f"https://techblock.top/etheros/#mcpToken={token}",
            wait_until="domcontentloaded",
            timeout=60000,
        )
        page.wait_for_selector("button:has-text('Turn On')", timeout=30000)
        pause(2.4)
        mark("boot")
        human_click(page, page.locator("button:has-text('Turn On')"))
        page.wait_for_selector("button:has-text('Generate Demo Phrase')", timeout=20000)
        pause(2.2)
        mark("enclave")
        human_click(page, page.locator("button:has-text('Generate Demo Phrase')"))
        pause(0.7)
        human_click(page, page.locator("button:has-text('Derive EVM Accounts')"))
        page.wait_for_selector("button:has-text('Sign In as OS Wallet')", timeout=20000)
        pause(2.0)
        mark("wallets")
        human_click(page, page.locator("button:has-text('Sign In as OS Wallet')"))
        page.wait_for_selector("text=My Computer", timeout=20000)
        pause(2.8)
        mark("desktop")

        state = mcp_json("etheros_get_app_state")
        if state.get("errorCode"):
            raise RuntimeError("tab not adopted")

        # Open MCP Studio from the desktop so the connection is visible.
        human_click(page, page.get_by_text("MCP & Tutorials", exact=True).first)
        page.wait_for_selector("text=External agent connected", timeout=15000)
        pause(3.4)
        mark("mcp-connected")

        mcp("etheros_tutorial_start", {
            "title": "Design a studio desk",
            "description": "Restyle windows, add elements, and create a launch board.",
            "aspect": "16:9",
        })
        pause(1.2)
        click_label("mcp", "Minimize")
        pause(0.6)

        mark("wallet-open")
        mcp("etheros_open_app", {"appId": "wallet"})
        pause(1.6)
        mcp("etheros_design_app", {
            "appId": "wallet",
            "customTitle": "Aurora Vault",
            "accentHex": "#E8A838",
            "surfaceTone": "warm-paper",
            "cornerRadius": "soft",
            "density": "comfortable",
            "bannerText": "Session vault. Keys stay in this tab.",
        })
        pause(1.5)
        mcp("etheros_customize_element", {
            "appId": "wallet",
            "customElement": {
                "id": "aurora-note",
                "kind": "note",
                "text": "MCP redesigned this vault live.",
                "styles": {
                    "color": "#3b2a12",
                    "background-color": "#f6e7c1",
                    "padding": "10px",
                    "border-radius": "12px",
                },
            },
        })
        pause(0.8)
        mcp("etheros_customize_element", {
            "appId": "wallet",
            "customElement": {
                "id": "aurora-badge",
                "kind": "badge",
                "text": "Designed by MCP",
                "styles": {
                    "background-color": "#e8a838",
                    "color": "#1b1408",
                    "padding": "4px 10px",
                    "border-radius": "999px",
                },
            },
        })
        mcp("etheros_record_tutorial_step", {
            "appId": "wallet",
            "title": "Restyle the vault",
            "detail": "Title, banner, note, and badge applied over MCP.",
        })
        pause(2.2)
        mark("wallet-designed")

        click_label("wallet", "NFTs")
        pause(1.1)
        click_label("wallet", "Tokens", exact=True)
        pause(0.7)
        click_label("wallet", "QR Receive")
        pause(1.8)
        click_label("wallet", "Close QR card", exact=True)
        pause(0.5)
        click_label("wallet", "Sign & Verify", exact=True)
        pause(1.4)
        mark("wallet-ops")
        type_label("wallet", "I verify ownership", "EtherOS studio check: Aurora Vault is ready.")
        pause(0.5)
        click_label("wallet", "Sign with OS Wallet", exact=True)
        pause(1.6)
        click_label("wallet", "Tokens", exact=True)
        pause(0.8)

        mark("notes-open")
        mcp("etheros_open_app", {"appId": "notes", "snapZone": "right"})
        pause(1.0)
        mcp("etheros_design_app", {
            "appId": "notes",
            "customTitle": "Studio Notes",
            "accentHex": "#5B8CFF",
            "surfaceTone": "midnight",
            "cornerRadius": "rounded",
            "density": "comfortable",
            "bannerText": "Write the brief, then ship it from the board.",
        })
        mcp("etheros_customize_element", {
            "appId": "notes",
            "customElement": {
                "id": "notes-card",
                "kind": "card",
                "text": "Today: finish the Aurora launch board.",
                "styles": {
                    "background-color": "#15233f",
                    "color": "#d7e4ff",
                    "padding": "10px",
                    "border-radius": "12px",
                    "border-color": "#5b8cff",
                    "border-width": "1px",
                    "border-style": "solid",
                },
            },
        })
        pause(1.6)
        click_label("notes", "New note")
        pause(0.6)
        type_label("notes", "Note title", "Aurora desk brief")
        type_label("notes", "Write plain text", "Vault restyle is live. Board, notes, and domains next.")
        pause(1.8)
        mark("notes-written")

        # Make room for the runtime app.
        click_label("wallet", "Minimize")
        click_label("notes", "Minimize")
        pause(0.5)

        mark("board-create")
        mcp("etheros_app_create", {"spec": SPEC, "open": True, "replace": True})
        pause(2.4)
        mcp("etheros_customize_element", {
            "appId": "demo:aurora-board",
            "customElement": {
                "id": "board-banner",
                "kind": "banner",
                "text": "Runtime app created over MCP for this tab only.",
                "styles": {
                    "background-color": "#3a2a10",
                    "color": "#f6e7c1",
                    "padding": "8px 12px",
                },
            },
        })
        pause(1.4)
        click_label("demo:aurora-board", "Harbor Wallet")
        pause(0.8)
        click_label("demo:aurora-board", "Open selected")
        pause(1.8)
        click_label("demo:aurora-board", "Back to board")
        pause(0.8)
        click_label("demo:aurora-board", "New brief")
        pause(1.0)
        # Form labels from the spec.
        type_label("demo:aurora-board", "Name the launch", "Glass Domain Kit")
        type_label("demo:aurora-board", "Who owns it", "Rin")
        pause(0.5)
        click_label("demo:aurora-board", "Add to board")
        pause(2.2)
        mark("board-used")

        click_label("demo:aurora-board", "Minimize Aurora")
        pause(0.4)
        mark("calculator")
        mcp("etheros_open_app", {"appId": "calculator"})
        pause(1.0)
        mcp("etheros_design_app", {
            "appId": "calculator",
            "customTitle": "Studio Calc",
            "accentHex": "#E8A838",
            "surfaceTone": "obsidian",
            "cornerRadius": "soft",
            "density": "comfortable",
            "bannerText": "Check the launch budget.",
        })
        pause(0.8)
        for label in ["2", "4", "×", "7", "="]:
            click_label("calculator", label, exact=True, pause=0.42)
        pause(1.6)
        mark("calc-done")

        click_label("calculator", "Minimize")
        mark("domains")
        mcp("etheros_open_app", {"appId": "domains"})
        pause(1.0)
        mcp("etheros_design_app", {
            "appId": "domains",
            "customTitle": "Name Atelier",
            "accentHex": "#3DDC97",
            "surfaceTone": "emerald-slate",
            "cornerRadius": "soft",
            "density": "comfortable",
            "bannerText": "Search, host, and style names from this desk.",
        })
        mcp("etheros_customize_element", {
            "appId": "domains",
            "customElement": {
                "id": "domain-badge",
                "kind": "badge",
                "text": "Emerald desk",
                "styles": {
                    "background-color": "#12382c",
                    "color": "#b8f5d8",
                    "padding": "4px 10px",
                    "border-radius": "999px",
                },
            },
        })
        pause(2.4)
        mark("domains-designed")

        click_label("domains", "Minimize")
        mark("browser")
        mcp("etheros_open_app", {"appId": "browser"})
        pause(1.0)
        mcp("etheros_design_app", {
            "appId": "browser",
            "customTitle": "Harbor Browser",
            "accentHex": "#7AA2FF",
            "surfaceTone": "midnight",
            "cornerRadius": "rounded",
            "density": "comfortable",
            "bannerText": "Web2 and Web3 pages, styled with the rest of the desk.",
        })
        pause(2.2)
        mark("browser-designed")

        # Final desk: bring the designed windows back, then save the tutorial.
        click_label("browser", "Minimize")
        mcp("etheros_tutorial_stop", {
            "title": "Design a studio desk",
            "outro": "EtherOS windows, elements, and a runtime app, designed live over MCP.",
        })
        pause(0.6)
        mcp("etheros_open_app", {"appId": "wallet", "snapZone": "left"})
        pause(0.4)
        mcp("etheros_open_app", {"appId": "demo:aurora-board", "snapZone": "right"})
        pause(3.6)
        mark("finale")
        page.screenshot(path=f"{OUT_DIR}/finale.png")
        pause(1.2)
        mark("end")

        video = page.video
        context.close()
        browser.close()
        raw = video.path()
        final_raw = f"{OUT_DIR}/live-take.webm"
        os.replace(raw, final_raw)
        with open(LOG_PATH, "w") as f:
            json.dump({"marks": marks, "video": final_raw}, f, indent=2)
        print("saved", final_raw)


if __name__ == "__main__":
    main()
