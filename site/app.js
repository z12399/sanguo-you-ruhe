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

const state = { data: {}, lineupIndex: {} };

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

async function load() {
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
    <h2 style="margin:0 0 8px;font-size:18px">全部目標的建議隊（點一列看理由）</h2>
    <div class="scroll"><table class="overview">
      <thead><tr><th>目標</th>${[1, 2, 3, 4, 5, 6, 7, 8].map((n) => `<th>${n}</th>`).join("")}<th>兵法</th></tr></thead>
      <tbody>${rows}</tbody></table></div>
    <p class="sub">數字＝出牌順序（第幾張上場）。卡下小字為星級、等級、銘文。兵法標「（推定）」的是模擬預設的淨化，結果檔沒有逐筆記錄施放，是依同設定的其他場推定有放；不是比較過的最佳兵法。</p>`;
  document.querySelectorAll("tr.go").forEach((tr) =>
    tr.addEventListener("click", () => { location.hash = tr.dataset.id; }));
}

function renderTarget(id) {
  const d = state.data[id];
  const view = document.getElementById("view");
  if (!d) { view.innerHTML = `<p class="loading">這個目標的資料尚未整理。</p>`; return; }
  const idx = state.lineupIndex[id] ?? Math.max(0, d.lineups.findIndex((l) => l.recommended));
  const l = d.lineups[idx];
  const p = placeOf(id);

  const tabs = d.lineups.map((x, i) =>
    `<button data-i="${i}" class="${i === idx ? "sel" : ""}">${esc(x.name)}${x.recommended ? "　★建議" : ""}</button>`).join("");

  const cards = [...l.cards].sort((a, b) => a.order - b.order).map((c) => `
    <div class="card">
      <div class="top-row"><span class="no">${esc(c.order)}</span><span class="nm">${esc(c.name)}</span>
        <span class="badge role">${esc(c.role)}</span></div>
      <div class="spec">${esc(c.star)} 星・Lv${esc(c.level)}</div>
      <div class="ins"><span>銘文</span> ${esc(c.inscription)}</div>
      <p class="why">${esc(c.why)}</p>
      <span class="badge basis ${basisClass(c.basis)}">${esc(c.basis)}</span>
    </div>`).join("");

  const s = l.strategy || {};
  const list = (arr) => (arr && arr.length ? `<ul>${arr.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : `<p class="sub">無</p>`);
  const srcs = (l.sources || []).map((x) => `<a href="${REPO}${encodeURI(x)}" target="_blank" rel="noopener">${esc(x)}</a>`).join("<br>");

  view.innerHTML = `
    <div class="head">
      <h2>${esc(p.day === "未知" ? "" : p.day)}${esc(p.session)}｜${esc(d.boss)}</h2>
      <span class="badge ${statusClass(d.status)}">${esc(d.status)}</span>
      <span class="meta">結論日期 ${esc(d.updated)}・敵方兵法：${esc(d.enemy_strategy)}</span>
    </div>
    <div class="tabs">${tabs}</div>
    <div class="summary">
      <p><span class="badge ${l.kind === "現有卡" ? "ok" : "warn"}">${esc(l.kind)}</span>　${esc(l.summary)}</p>
      <p class="res">模擬結果：${esc(l.result)}</p>
    </div>
    <div class="board">${cards}</div>
    <div class="grid2">
      <div class="box strat"><h3>兵法 <span class="badge ${s.tested === true ? "ok" : s.tested ? "warn" : ""}">${s.tested === true ? "模擬有放" : s.tested ? "推定有放" : "未測"}</span></h3>
        <dl><dt>兵法</dt><dd>${esc(s.name)}</dd><dt>等級</dt><dd>${esc(s.level)}</dd>
        <dt>起始</dt><dd>${esc(s.start_turn)}</dd><dt>間隔</dt><dd>${esc(s.interval)}</dd></dl>
        <p>${esc(s.note)}</p></div>
      <div class="box"><h3>王的威脅</h3>${list(d.threats)}</div>
      <div class="box"><h3>注意事項</h3>${list(l.notes)}</div>
      <div class="box"><h3>還沒驗證的地方</h3>${list(d.gaps)}</div>
      <div class="box src"><h3>來源文件</h3>${srcs || "無"}</div>
    </div>
    <p class="sub" style="margin-top:14px"><a href="#">← 回到全部目標總覽</a></p>`;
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
