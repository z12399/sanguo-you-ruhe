// 魔王與邪神佈陣表：讀 data/targets/<id>.json 後在前端組畫面，無建置步驟。
"use strict";

const REPO = "https://github.com/z12399/sanguo-you-ruhe/blob/main/";
const DAYS = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"];
const ROWS = ["早場", "晚場", "邪神"];
// 魔王固定編號；邪神依資料檔的 day 欄位擺放。
const TARGET_IDS = ["1000", "1010", "1001", "1011", "1002", "1012", "1003", "1013",
                    "1004", "1014", "1005", "1015", "1100", "1101"];
const FALLBACK = {
  "1000": ["週一", "早場"], "1010": ["週一", "晚場"], "1001": ["週二", "早場"], "1011": ["週二", "晚場"],
  "1002": ["週三", "早場"], "1012": ["週三", "晚場"], "1003": ["週四", "早場"], "1013": ["週四", "晚場"],
  "1004": ["週五", "早場"], "1014": ["週五", "晚場"], "1005": ["週六", "早場"], "1015": ["週六", "晚場"],
  "1100": ["未知", "邪神"], "1101": ["未知", "邪神"],
};

const state = { data: {}, lineupIndex: {}, ins: { items: {} }, runes: { items: {} } };

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function basisClass(b) {
  if (!b) return "";
  if (b.includes("已確認")) return "ok";
  if (b.includes("使用者")) return "acc";
  if (b.includes("待驗證")) return "warn";
  return "";
}
function statusClass(s) {
  if (!s) return "";
  if (s.includes("定案") || s.includes("驗證")) return "ok";
  if (s.includes("篩選")) return "warn";
  return "";
}

// 「推拿 5」「豪氣（五階）」「藍瞳!」→ 查表用的鍵「推拿5」「豪氣」「藍瞳」
const insKey = (s) => String(s ?? "").replace(/（[^）]*）|\([^)]*\)/g, "").replace(/[\s!！]/g, "");
function insInfo(text) { return state.ins.items[insKey(text)] || null; }
function runeInfo(text) { return state.runes.items[insKey(text)] || null; }

const VERDICT_CLASS = { "可用": "ok", "相近": "", "較差": "warn", "不可": "acc", "未確認": "" };

async function load() {
  const insP = fetch("data/inscriptions.json", { cache: "no-cache" })
    .then((r) => (r.ok ? r.json() : null)).then((j) => { if (j) state.ins = j; }).catch(() => {});
  const runeP = fetch("data/runes.json", { cache: "no-cache" })
    .then((r) => (r.ok ? r.json() : null)).then((j) => { if (j) state.runes = j; }).catch(() => {});
  await Promise.all([insP, runeP]);
  await Promise.all(TARGET_IDS.map(async (id) => {
    try {
      const r = await fetch(`data/targets/${id}.json`, { cache: "no-cache" });
      if (r.ok) state.data[id] = await r.json();
    } catch (_) { /* 缺檔：畫面顯示尚未整理 */ }
  }));
}

function placeOf(id) {
  const d = state.data[id];
  const [fd, fs] = FALLBACK[id];
  return { day: d && DAYS.includes(d.day) ? d.day : fd, session: d?.session || fs };
}

function nowSlot() {
  const t = new Date();
  const day = DAYS[(t.getDay() + 6) % 7];
  const h = t.getHours();
  const session = day === "週日" ? "邪神" : h < 16 ? "早場" : "晚場";
  return { day, session };
}

function renderWeek(selId) {
  const now = nowSlot();
  const cells = {};
  const unknownGods = [];
  for (const id of TARGET_IDS) {
    const p = placeOf(id);
    if (p.session === "邪神" && !DAYS.includes(p.day)) { unknownGods.push(id); continue; }
    cells[`${p.day}|${p.session}`] = id;
  }
  // 星期未確認的邪神先放週六、週日空格，格內註明。
  for (const id of unknownGods) {
    const free = ["週六", "週日"].find((d) => !cells[`${d}|邪神`]);
    if (free) cells[`${free}|邪神`] = id;
  }
  let html = `<div></div>` + DAYS.map((d) =>
    `<div class="h${d === now.day ? " today" : ""}">${d}${d === now.day ? "（今天）" : ""}</div>`).join("");
  for (const row of ROWS) {
    html += `<div class="rowh">${row}</div>`;
    for (const day of DAYS) {
      const id = cells[`${day}|${row}`];
      if (!id) { html += `<div class="empty"></div>`; continue; }
      const d = state.data[id];
      const cls = [id === selId ? "sel" : "", day === now.day && row === now.session ? "now" : "",
                   d ? "" : "missing"].join(" ");
      const name = d ? d.boss : "尚未整理";
      const note = d && row === "邪神" && !DAYS.includes(d.day) ? "星期未確認" : (d ? d.status : "");
      html += `<a class="${cls}" href="#${id}"><b>${esc(name)}</b><small>${esc(note)}</small></a>`;
    }
  }
  document.getElementById("week").innerHTML = html;
}

function recommended(d) {
  return d.lineups.find((l) => l.recommended) || d.lineups[0];
}

function renderOverview() {
  const rows = TARGET_IDS.map((id) => {
    const d = state.data[id];
    const p = placeOf(id);
    const label = `${p.day === "未知" ? "" : p.day}${p.session}`;
    if (!d) return `<tr><td class="t"><b>${esc(label)}</b><small>尚未整理</small></td><td colspan="9"></td></tr>`;
    const l = recommended(d);
    const byOrder = {};
    for (const c of l.cards) byOrder[c.order] = c;
    const cols = [1, 2, 3, 4, 5, 6, 7, 8].map((n) => {
      const c = byOrder[n];
      return c ? `<td class="c">${esc(c.name)}<small>${esc(c.star)}★ Lv${esc(c.level)}・${esc(c.inscription)}</small></td>` : `<td class="c">—</td>`;
    }).join("");
    const s = l.strategy || {};
    const strat = s.tested ? `${esc(s.name)} ${esc(s.level)}<small>${esc(s.start_turn)}・${esc(s.interval)}</small>`
                           : `<span class="badge">未知</span>`;
    return `<tr class="go" data-id="${id}"><td class="t"><b>${esc(label)}</b><small>${esc(d.boss)}</small></td>${cols}<td class="c">${strat}</td></tr>`;
  }).join("");
  document.getElementById("view").innerHTML = `
    <h2 class="ovh">全部目標的建議隊</h2>
    <div class="scroll"><table class="overview">
      <thead><tr><th>目標</th>${[1, 2, 3, 4, 5, 6, 7, 8].map((n) => `<th>${n}</th>`).join("")}<th>兵法</th></tr></thead>
      <tbody>${rows}</tbody></table></div>
    <p class="sub">點一列看陣容思路與理由。數字是出牌順序；卡下小字是星級、等級、銘文。</p>`;
  document.querySelectorAll("tr.go").forEach((tr) =>
    tr.addEventListener("click", () => { location.hash = tr.dataset.id; }));
}

function shortResult(r) {
  return String(r || "").split("；")[0].replace(/（[^）]*）/g, "");
}

function renderTarget(id) {
  const d = state.data[id];
  const view = document.getElementById("view");
  if (!d) { view.innerHTML = `<p class="loading">這個目標的資料尚未整理。</p>`; return; }
  const idx = state.lineupIndex[id] ?? Math.max(0, d.lineups.findIndex((l) => l.recommended));
  const l = d.lineups[idx];
  const p = placeOf(id);
  const list = (arr) => (arr && arr.length ? `<ul>${arr.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : "");

  const tabs = d.lineups.length < 2 ? "" : `<div class="tabs">${d.lineups.map((x, i) =>
    `<button data-i="${i}" class="${i === idx ? "sel" : ""}">${x.recommended ? "★ " : ""}${esc(x.name)}${x.ceiling ? "（上限測試）" : ""}</button>`).join("")}</div>`;

  const sorted = [...l.cards].sort((a, b) => a.order - b.order);
  const hasRune = sorted.some((c) => c.rune && c.rune !== "無");

  // 主表：一張卡一行，只放上場需要知道的
  const rows = sorted.map((c) => {
    const info = insInfo(c.inscription);
    const tip = [c.inscription_use, info ? `效果：${info.effect}` : ""].filter(Boolean).join("\n");
    const rune = hasRune ? `<td class="in">${c.rune && c.rune !== "無" ? esc(c.rune) : "—"}</td>` : "";
    return `<tr>
      <td class="no"><span>${esc(c.order)}</span></td>
      <td class="nm">${esc(c.name)}</td>
      <td class="sl"><span class="star">${esc(c.star)}★</span> ${esc(c.level)}</td>
      <td class="in"${tip ? ` title="${esc(tip)}"` : ""}>${esc(c.inscription)}</td>
      ${rune}
      <td class="rl">${esc(c.role)}</td>
    </tr>`;
  }).join("");

  const s = l.strategy || {};
  const stTag = s.tested === true ? "" : s.tested ? `<span class="badge warn">推定</span>` : `<span class="badge">未測</span>`;
  const strat = s.name ? `${esc(s.name)} ${esc(s.level)}・${esc(s.start_turn)}起・${esc(s.interval)} ${stTag}` : "未知";

  // 理由：每張卡一段，銘文用途與效果附在下面
  const reasons = sorted.map((c) => {
    const info = insInfo(c.inscription);
    const ins = [c.inscription_use, info ? `效果：${info.effect}` : ""].filter(Boolean).join("；");
    const flag = c.basis && !c.basis.includes("已確認") ? ` <span class="badge ${basisClass(c.basis)}">${esc(c.basis)}</span>` : "";
    const sk = c.skills && c.skills.length ? `<div class="eff">${c.skills.map((k) => `${esc(k.name)}：${esc(k.effect)}`).join("<br>")}</div>` : "";
    return `<li><b>${esc(c.order)}. ${esc(c.name)}</b>${flag}　${esc(c.why)}
      ${ins ? `<div class="eff">${esc(c.inscription)}：${esc(ins)}</div>` : ""}${sk}</li>`;
  }).join("");

  const alts = (l.alternatives || []).map((a) => `<tr>
      <td>${esc(a.slot)}</td><td><b>${esc(a.option)}</b></td><td>${esc(a.result)}</td>
      <td><span class="badge ${VERDICT_CLASS[a.verdict] ?? ""}">${esc(a.verdict)}</span></td></tr>`).join("");
  const srcs = (l.sources || []).map((x) => `<a href="${REPO}${encodeURI(x)}" target="_blank" rel="noopener">${esc(x)}</a>`).join("<br>");

  view.innerHTML = `
    <div class="head">
      <h2>${esc(p.day === "未知" ? "" : p.day)}${esc(p.session)}｜${esc(d.boss)}</h2>
      <span class="meta">更新 ${esc(d.updated)}</span>
    </div>
    ${d.idea && d.idea.length ? `<section class="idea"><h3>陣容思路</h3>${list(d.idea)}</section>` : ""}
    ${tabs}
    ${!l.recommended || !d.idea ? `<p class="lsum">${esc(l.summary)}</p>` : ""}
    <section class="box lineup">
      <div class="scroll-x"><table class="lt">
        <thead><tr><th>#</th><th>卡</th><th>星・級</th><th>銘文</th>${hasRune ? "<th>符文</th>" : ""}<th>作用</th></tr></thead>
        <tbody>${rows}</tbody></table></div>
      <div class="facts">
        <div><b>兵法</b>${strat}</div>
        <div><b>模擬</b>${esc(shortResult(l.result))}</div>
      </div>
    </section>

    <details><summary>每張卡為什麼這樣排</summary><ol class="why">${reasons}</ol></details>
    ${alts ? `<details><summary>換卡、換銘文的結果（${(l.alternatives || []).length}）</summary>
      <div class="scroll-x"><table class="altt"><tbody>${alts}</tbody></table></div></details>` : ""}
    <details><summary>完整結果與注意事項</summary>
      ${l.recommended && d.idea ? `<p>${esc(l.summary)}</p>` : ""}
      <p><b>模擬：</b>${esc(l.result)}</p>
      ${s.note ? `<p><b>兵法：</b>${esc(s.note)}</p>` : ""}
      ${list(l.notes)}</details>
    <details><summary>王的技能</summary>${list(d.threats)}<p><b>敵方兵法：</b>${esc(d.enemy_strategy)}</p></details>
    <details><summary>還沒驗證的地方</summary>${list(d.gaps)}${srcs ? `<p class="src">來源：<br>${srcs}</p>` : ""}</details>
    <p class="sub" style="margin-top:14px"><a href="#">← 回到總覽</a></p>`;
  view.querySelectorAll(".tabs button").forEach((b) => b.addEventListener("click", () => {
    state.lineupIndex[id] = Number(b.dataset.i);
    renderTarget(id);
  }));
}

function route() {
  const id = location.hash.slice(1);
  renderWeek(id);
  if (TARGET_IDS.includes(id)) renderTarget(id); else renderOverview();
  window.scrollTo({ top: 0 });
}

document.getElementById("view").innerHTML = `<p class="loading">載入中…</p>`;
load().then(() => { window.addEventListener("hashchange", route); route(); });
