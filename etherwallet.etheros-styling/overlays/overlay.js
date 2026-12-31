(function () {
  const icons = {
    send: '<svg viewBox="0 0 24 24"><path d="M4 12h12"/><path d="M12 6l6 6-6 6"/></svg>',
    receive: '<svg viewBox="0 0 24 24"><path d="M12 4v12"/><path d="M7 11l5 5 5-5"/><path d="M5 20h14"/></svg>',
    swap: '<svg viewBox="0 0 24 24"><path d="M7 7h11l-3-3"/><path d="M17 17H6l3 3"/></svg>',
    bridge: '<svg viewBox="0 0 24 24"><path d="M4 16c4-8 12-8 16 0"/><path d="M4 16h16"/><path d="M8 16v3M16 16v3"/></svg>',
    guard: '<svg viewBox="0 0 24 24"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/></svg>',
  };

  const state = {
    account: "OS Wallet",
    domain: "vault.eth",
    address: "0x",
    chain: "Ethereum",
    eth: "0.00",
    usd: "0",
    liquid: "0",
    usdc: "0",
    baseEth: "0.00",
    slip: "0.5",
    quote: "0",
    minOut: "0",
    rate: "",
    impact: "",
    approvals: [
      { id: "uni", name: "Uniswap Router", asset: "USDC", cap: "Unlimited", risk: true },
      { id: "aave", name: "Aave V3", asset: "USDC", cap: "2,500", risk: false },
      { id: "sea", name: "OpenSea", asset: "WETH", cap: "1.50", risk: false },
    ],
  };

  function el(html) {
    const t = document.createElement("template");
    t.innerHTML = html.trim();
    return t.content.firstElementChild;
  }
  function root() { return document.getElementById("etherwallet-root"); }

  function money(value) {
    return /^[0-9]/.test(String(value)) ? "$" + value : value;
  }

  function renderHome() {
    const host = root();
    const baseView = state.chain === "Base";
    const values = {
      account: state.account,
      domain: state.domain,
      chain: state.chain,
      eth: baseView ? state.baseEth : state.eth,
      ethRow: state.eth,
      unit: baseView ? "ETH on Base" : "ETH",
      kicker: baseView ? "Base balance" : "Available balance",
      usd: money(state.usd),
      liquid: money(state.liquid),
      usdc: state.usdc,
      base: state.baseEth,
      address: state.address,
      rate: state.rate ? "1 ETH = " + state.rate + " USDC" : "Live quote",
      impact: state.impact || "—",
    };
    Object.entries(values).forEach(([key, value]) => {
      host.querySelectorAll(`[data-bind='${key}']`).forEach((node) => { node.textContent = value; });
    });
  }

  function openSheet(name) {
    const host = root();
    host.querySelectorAll(".ew-sheet").forEach((s) => s.classList.toggle("open", s.dataset.sheet === name));
    host.querySelector(".ew-shell").style.visibility = name ? "hidden" : "visible";
  }

  function renderApprovals() {
    const box = root().querySelector("[data-approvals]");
    box.innerHTML = state.approvals.map((a) => `
      <article class="ew-card">
        <header>
          <div><b>${a.name}</b><div class="ew-muted">${a.asset} allowance</div></div>
          <div class="${a.risk ? "ew-risk" : "ew-ok"}">${a.cap}</div>
        </header>
        ${a.risk ? `<button data-ew="revoke" data-id="${a.id}">Revoke unlimited approval</button>` : `<div class="ew-muted" style="margin-top:8px">Scoped to this position. It cannot spend more than the cap.</div>`}
      </article>
    `).join("");
  }

  function applyQuote() {
    const host = root();
    const out = host.querySelector("[data-ew='swap-out']");
    if (out) out.value = state.quote + " USDC";
    const min = host.querySelector("[data-min]");
    if (min) min.textContent = state.minOut + " USDC";
    renderHome();
  }

  window.EtherWallet = {
    state,
    mount(assets) {
      if (root()) root().remove();
      const node = el(`
        <div id="etherwallet-root" style="background-image:url('${assets.bg}')">
          <div class="ew-shell">
            <div class="ew-top">
              <div class="ew-brand">
                <img alt="EtherWallet" src="${assets.icon}">
                <div><strong>EtherWallet</strong><span>Self-custody session</span></div>
              </div>
              <div class="ew-live">Live</div>
            </div>
            <div class="ew-chips">
              <button class="ew-chip" data-ew="account"><span class="ew-muted">Account</span><b data-bind="account"></b><span class="ew-muted" data-bind="domain"></span></button>
              <button class="ew-chip" data-ew="chain"><span class="ew-muted">Network</span><b data-bind="chain"></b><span class="ew-muted">Tap to switch</span></button>
            </div>
            <section class="ew-hero">
              <div class="ew-orbit"></div>
              <div class="ew-kicker" data-bind="kicker">Available balance</div>
              <div class="ew-balance"><span data-bind="eth"></span><small data-bind="unit">ETH</small></div>
              <div class="ew-usd" data-bind="usd"></div>
              <div class="ew-meter">
                <div><span class="ew-muted">Portfolio</span><b data-bind="liquid"></b></div>
                <div><span class="ew-muted">USDC</span><b data-bind="usdc"></b></div>
                <div><span class="ew-muted">Base ETH</span><b data-bind="base"></b></div>
              </div>
            </section>
            <div class="ew-actions">
              ${["send","receive","swap","bridge","guard"].map((k) => `
                <button class="ew-action" data-ew="${k}"><i>${icons[k]}</i><span>${k[0].toUpperCase()+k.slice(1)}</span></button>
              `).join("")}
            </div>
            <div class="ew-opts">
              <button data-ew="opt-exact">Exact spend</button>
              <button data-ew="opt-slip">Slippage lock</button>
              <button data-ew="opt-chain">Chain check</button>
            </div>
            <div class="ew-panel">
              <div class="ew-row"><img alt="" src="${assets.eth}"><div class="grow"><b>Ether</b><span class="ew-muted">Ethereum</span></div><b data-bind="ethRow"></b></div>
              <div class="ew-row"><img alt="" src="${assets.usdc}"><div class="grow"><b>USD Coin</b><span class="ew-muted">Exact approval only</span></div><b data-bind="usdc"></b></div>
              <div class="ew-row"><img alt="" src="${assets.base}"><div class="grow"><b>Base Ether</b><span class="ew-muted">Separate chain balance</span></div><b data-bind="base"></b></div>
              <div class="ew-safe">Review every permission. Approve only the tokens and amount this action needs.</div>
              <div class="ew-card">
                <header><b>Session activity</b><span class="ew-muted" data-activity-count>Ready</span></header>
                <div class="ew-muted" data-activity style="margin-top:8px">No transfers yet. Every action opens a review before it is signed.</div>
              </div>
            </div>
          </div>

          <section class="ew-sheet" data-sheet="send">
            <button class="ew-back" data-ew="home">Back</button>
            <h2>Send</h2>
            <div class="ew-muted">A transfer moves value. It does not approve a contract to spend your tokens.</div>
            <div class="ew-stage"><img alt="" src="${assets.eth}"><div><b>0.05 ETH</b><div class="ew-muted">to trader.crypto on <span data-bind="chain"></span></div></div></div>
            <div class="ew-field"><label>Recipient</label><input data-ew="send-to" value="" placeholder="name or address"></div>
            <div class="ew-field"><label>Amount</label><input data-ew="send-amount" value="" placeholder="0.00"></div>
            <div class="ew-quote"><div><span>Network</span><b data-bind="chain"></b></div><div><span>Resolved</span><b>trader.crypto</b></div></div>
            <button class="ew-primary" data-ew="send-review">Review transfer</button>
          </section>

          <section class="ew-sheet" data-sheet="receive">
            <button class="ew-back" data-ew="home">Back</button>
            <h2>Receive</h2>
            <div class="ew-muted">Share only the address for the chain you intend to receive on.</div>
            <div class="ew-card" style="text-align:center;padding:22px">
              <img alt="" src="${assets.icon}" style="width:112px;height:112px;border-radius:28px">
              <div style="margin-top:12px" data-bind="domain"></div>
              <div class="ew-muted" data-bind="address"></div>
              <div class="ew-muted" style="margin-top:8px"><span data-bind="chain"></span> only</div>
            </div>
            <button class="ew-primary" data-ew="home">Done</button>
          </section>

          <section class="ew-sheet" data-sheet="swap">
            <button class="ew-back" data-ew="home">Back</button>
            <h2>Swap</h2>
            <div class="ew-stage"><img alt="" src="${assets.eth}"><div><b>Sell Ether</b><div class="ew-muted">Live route into USD Coin</div></div><img alt="" src="${assets.usdc}"></div>
            <div class="ew-field"><label>You sell</label><input data-ew="swap-amount" value="0.5"></div>
            <div class="ew-field"><label>You receive</label><input data-ew="swap-out" value="" readonly></div>
            <div class="ew-seg">
              <button data-ew="slip" data-slip="0.1">0.1%</button>
              <button class="on" data-ew="slip" data-slip="0.5">0.5%</button>
              <button data-ew="slip" data-slip="1.0">1.0%</button>
            </div>
            <div class="ew-quote">
              <div><span>Rate</span><b data-bind="rate"></b></div>
              <div><span>Price impact</span><b data-bind="impact"></b></div>
              <div><span>Minimum received</span><b data-min></b></div>
            </div>
            <div class="ew-warn">Slippage lock keeps a minimum. If the fill would land below it, the swap should fail instead of taking a worse price.</div>
            <button class="ew-primary" data-ew="swap-review">Review swap</button>
          </section>

          <section class="ew-sheet" data-sheet="bridge">
            <button class="ew-back" data-ew="home">Back</button>
            <h2>Bridge</h2>
            <div class="ew-bridge-art"><img alt="" src="${assets.eth}"><div class="ew-bridge-line"></div><img alt="" src="${assets.base}"></div>
            <div class="ew-chips">
              <div class="ew-chip"><span class="ew-muted">From</span><b>Ethereum</b></div>
              <div class="ew-chip"><span class="ew-muted">To</span><b>Base</b></div>
            </div>
            <div class="ew-field"><label>Amount</label><input data-ew="bridge-amount" value="0.25"></div>
            <div class="ew-warn">Chain check: Ether on Ethereum is not the same balance as Ether on Base. Confirm the destination before you sign.</div>
            <button class="ew-primary" data-ew="bridge-review">Review bridge</button>
          </section>

          <section class="ew-sheet" data-sheet="guard">
            <button class="ew-back" data-ew="home">Back</button>
            <h2>Guard</h2>
            <div class="ew-muted">Spend permissions currently open for this account.</div>
            <div data-approvals></div>
            <div class="ew-safe">Unlimited approvals are the risk. A scoped cap limits what a contract can take.</div>
          </section>

          <section class="ew-sheet" data-sheet="review">
            <button class="ew-back" data-ew="home">Back</button>
            <h2 data-review-title>Review</h2>
            <div class="ew-quote" data-review-lines></div>
            <div class="ew-warn" data-review-warn></div>
            <button class="ew-primary" data-ew="confirm">Sign on this device</button>
          </section>

          <section class="ew-sheet" data-sheet="sign">
            <div class="ew-sign">
              <div class="ew-pulse"><img alt="" src="${assets.icon}"></div>
              <h2>Signing</h2>
              <div class="ew-muted" data-sign-label>Confirming on this device</div>
            </div>
          </section>

          <section class="ew-sheet" data-sheet="done">
            <div class="ew-done">
              <img alt="" src="${assets.icon}" style="width:92px;height:92px;border-radius:24px">
              <h2 data-done-title>Done</h2>
              <div class="ew-muted" data-done-detail></div>
            </div>
            <button class="ew-primary" data-ew="home">Back to EtherWallet</button>
          </section>
        </div>
      `);
      document.body.appendChild(node);
      node.querySelectorAll(".ew-sheet").forEach((sheet) => {
        sheet.style.backgroundImage = `url('${assets.bg}')`;
      });
      renderHome();
      renderApprovals();
      applyQuote();
      node.addEventListener("click", (event) => {
        const btn = event.target.closest("[data-ew]");
        if (!btn) return;
        const action = btn.dataset.ew;
        window.EtherWallet.lastAction = action;
        if (action === "home") openSheet("");
        if (["send","receive","swap","bridge","guard"].includes(action)) openSheet(action);
        if (action === "opt-exact") openSheet("guard");
        if (action === "opt-slip") openSheet("swap");
        if (action === "opt-chain") openSheet("bridge");
        if (action === "slip") {
          state.slip = btn.dataset.slip;
          node.querySelectorAll("[data-ew='slip']").forEach((b) => b.classList.toggle("on", b === btn));
          const quote = Number(String(state.quote || "0").replace(/,/g, ""));
          const slip = Number(state.slip);
          if (quote > 0) state.minOut = (quote * (1 - slip / 100)).toFixed(4);
          applyQuote();
        }
        if (action === "send-review") {
          window.EtherWallet.review("Confirm send", [
            ["To", "trader.crypto"],
            ["Amount", (node.querySelector("[data-ew='send-amount']").value || "0.05") + " ETH"],
            ["Network", state.chain],
            ["Approval", "None. This is a transfer."],
          ], "Read the recipient and the amount. A send cannot be pulled back after it is signed.");
        }
        if (action === "swap-review") {
          window.EtherWallet.review("Confirm swap", [
            ["Sell", "0.5 ETH"],
            ["Receive at least", node.querySelector("[data-min]").textContent],
            ["Slippage", state.slip + "%"],
            ["Guard", "Minimum received is locked"],
          ], "If the fill would land below the minimum, the swap should fail instead of taking a worse price.");
        }
        if (action === "bridge-review") {
          window.EtherWallet.review("Confirm bridge", [
            ["From", "Ethereum"],
            ["To", "Base"],
            ["Amount", "0.25 ETH"],
            ["Arrival", "Base balance, not Ethereum"],
          ], "Check the destination chain. Bridging to the wrong network leaves the funds on that chain.");
        }
        if (action === "revoke") {
          window.EtherWallet.review("Revoke approval", [
            ["Contract", "Uniswap Router"],
            ["Asset", "USDC"],
            ["New allowance", "0"],
          ], "Revoking sets the allowance back to zero, so that contract can no longer spend this token.");
        }
      });
    },
    set(partial) {
      Object.assign(state, partial);
      renderHome();
      if (partial.approvals) renderApprovals();
      if (partial.activity) {
        const host = root();
        host.querySelector("[data-activity]").textContent = partial.activity;
        host.querySelector("[data-activity-count]").textContent = partial.activityCount || "Updated";
      }
      if (partial.quote || partial.minOut || partial.rate || partial.impact) applyQuote();
    },
    review(title, lines, warn) {
      const host = root();
      host.querySelector("[data-review-title]").textContent = title;
      host.querySelector("[data-review-lines]").innerHTML = lines.map(([k, v]) => `<div><span>${k}</span><b>${v}</b></div>`).join("");
      host.querySelector("[data-review-warn]").textContent = warn;
      openSheet("review");
    },
    sign(label) {
      const host = root();
      host.querySelector("[data-sign-label]").textContent = label;
      openSheet("sign");
    },
    done(title, detail) {
      const host = root();
      host.querySelector("[data-done-title]").textContent = title;
      host.querySelector("[data-done-detail]").textContent = detail;
      openSheet("done");
    },
    show(name) { openSheet(name === "home" ? "" : name); },
  };
})();
