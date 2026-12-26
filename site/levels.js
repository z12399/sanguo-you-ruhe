// 爭鋒與闖天關關卡資料：讀 data/levels-*.json 後組畫面，無建置步驟。
"use strict";

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const num = (n) => Number(n).toLocaleString("en-US");
const view = document.getElementById("view");
const data = {};
let tab = location.hash === "#smash" ? "sm" : "zf";
let route = 0;

async function load(name) {
  if (!data[name]) data[name] = await (await fetch(`data/${name}.json`, { cache: "no-cache" })).json();
  return data[name];
}

function cardsHtml(cards) {
  return `<div class="cards">${cards.map((c) =>
    `<span class="${c.random ? "r" : ""}">${esc(c.name)} ${c.star}★${c.level} <small>${esc(c.ins)}</small></span>`).join("")}</div>`;
}

function starsDone(text) {
  const m = String(text).match(/(\d+)/);
  return m ? Number(m[1]) : 0;
}

let budget = null;
function bindBudget(d, plans) {
  const panel = document.getElementById("budget");
  if (!panel) return;
  const inputs = routeInputs(d.routes, plans);
  if (!budget) {
    budget = d.routes.map(r => {
      const got = starsDone(d.progress.find(x => x.route === r.name)?.stars);
      let sum = 0;
      return r.stages.filter(s => (sum += s.star) <= got).length;
    });
    budget.push(7);
  }
  panel.innerHTML = `<summary>精力分配試算 · 比較星數和元寶</summary>
    <p class="note">填入已過關數和這批可用精力。預填上次進度，精力以 7 點為例。修改只用於本頁試算。</p>
    <div class="budget-fields">${["魏已過","蜀已過","吳已過","精力"].map((t,i) =>
      `<label>${t}<input type="number" inputmode="numeric" min="${i===3?1:0}" max="${i===3?21:35}" required value="${budget[i]}"></label>`).join("")}</div>
    <div id="estimate" aria-live="polite"></div>
    <p class="note">路徑假設每戰都過。換隊請展開下方路線模擬，依名稱查順序。平均值已計大退重試，令牌數等於過關數。使用舊計畫的勝且無陣亡率，含滿血單關，未計三線共用殘血和攻擊變化。只算到第 35 關，不含排名與累積獎勵。<a href="https://github.com/z12399/sanguo-you-ruhe/blob/main/docs/zhengfeng-budget-20261226.md">方法與限制</a></p>`;
  const fields = [...panel.querySelectorAll("input")];
  const target = panel.querySelector("#estimate");
  function update() {
    if (fields.some(f => !f.validity.valid)) {
      target.textContent = "請輸入整數，已過 0～35 關、精力 1～21 點。";
      return;
    }
    budget = fields.map(f => f.valueAsNumber);
    const [a,b,c,n] = budget;
    const results = ["stars","money"].map(key => planBudget(inputs,[a,b,c],n,key));
    const same = JSON.stringify(results[0].path) === JSON.stringify(results[1].path)
      && ["stars","money","wins"].every(k => results[0][k].toFixed(1) === results[1][k].toFixed(1));
    target.innerHTML = results.slice(0,same?1:2).map((x,i) => {
      const path = x.path.map(t => "魏蜀吳"[t.i] + " " + t.start + (t.start===t.end?"":"～"+t.end)).join(" → ");
      const title = same ? "兩種目標路徑相同" : i===0 ? "星數優先" : "元寶優先";
      const swaps = x.path.flatMap(t => {
        const p = plans.find(v => v.route === d.routes[t.i].name);
        return p.stages.slice(t.start-1,t.end).filter((s,j,list) => !j || s.lineup !== list[j-1].lineup)
          .map(s => "魏蜀吳"[t.i] + s.stage + " 用 " + esc(s.lineup));
      });
      return `<div class="budget-result"><strong>${title}</strong>　${path || "已達試算上限"}<br>平均新增 ${x.stars.toFixed(1)} 星 · ${x.money.toFixed(1)} 元寶 · ${x.wins.toFixed(1)} 令牌<small style="display:block;margin-top:6px">${swaps.join("，")}</small></div>`;
    }).join("");
  }
  panel.addEventListener("input",update);
  update();
}

async function showZf() {
  const [levels, live] = await Promise.all([load("levels-zhengfeng"), load("levels-zhengfeng-live").catch(() => null)]);
  const plans = await load("zhengfeng-plan").catch(() => []);
  if (tab !== "zf") return;
  const d = { ...levels, ...live };
  const r = d.routes[route];
  const plan = plans.find((p) => p.route === r.name.replace("国", "國").replace("线", "線").replace("吴", "吳"));
  const prog = d.progress.find((p) => p.route === r.name);
  // 依星數推算已過的關（前面的關星數累加）。
  let acc = 0, doneTo = 0;
  const got = prog ? starsDone(prog.stars) : 0;
  for (const s of r.stages) { if (acc + s.star <= got) { acc += s.star; doneTo = s.stage; } else break; }
  view.innerHTML = `
    <div class="tabs">${d.routes.map((x, i) =>
      `<button data-r="${i}" class="${i === route ? "sel" : ""}">${esc(x.name)}</button>`).join("")}</div>
    <p class="note">目前進度（${esc(d.updated)}）：${d.progress.map((p) =>
      `${esc(p.route)} <b>${esc(p.stars)}</b>`).join("、")}。底色綠＝已通過（依星數推算）。</p>
    ${nextStage(r, doneTo, plan, live && prog)}
    ${live && plans.length === 3 ? '<details id="budget"></details>' : ""}
    <details><summary>規則、陣容與陣亡紀錄</summary>
      <div class="sec"><b>規則</b><ul class="plain">${d.rules.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></div>
      <div class="sec"><b>用過的陣容</b><ul class="plain">${d.lineups.map((x) =>
        `<li>${esc(x.route)} ${esc(x.stages)}：${esc(x.cards)}；兵法 ${esc(x.strategy)}（${esc(x.sim)}）</li>`).join("")}</ul></div>
      <div class="sec"><b>已陣亡（本次活動不能再用）</b><ul class="plain">${d.deaths.map((x) =>
        `<li>${esc(x.card)}：${esc(x.when)}</li>`).join("")}</ul></div>
      <div class="sec"><b>心得</b><ul class="plain">${d.lessons.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></div>
    </details>
    ${plan ? planHtml(plan) : ""}
    <div class="filter"><input id="q" placeholder="搜尋卡名或主將" size="18"></div>
    <div class="scroll-x"><table class="lv"><thead><tr>
      <th>關</th><th>主將</th><th>星</th><th>城牆</th><th>兵法</th><th>敵卡（名 星★等級 銘文）</th></tr></thead>
      <tbody>${r.stages.map((s) => `<tr class="${s.stage <= doneTo ? "done" : ""} ${s.wall >= 999999 ? "hard" : ""}" data-k="${esc(s.name + " " + s.cards.map((c) => c.name).join(" "))}">
        <td class="n">${s.stage}</td><td class="n">${esc(s.name)}<br><small>Lv${s.level}</small></td>
        <td class="n">${"★".repeat(s.star)}</td>
        <td class="n">${s.wall >= 999999 ? "<b>全滅才勝</b>" : num(s.wall)}</td>
        <td class="n">${esc(s.strategy)}</td><td>${cardsHtml(s.cards)}</td></tr>`).join("")}</tbody></table></div>
    <p class="note">來源：${esc(d.source)}。「隨機：A／B」表示該格從列出的卡中抽一張。城牆 999,999 的關要消滅全部敵卡才算勝。</p>`;
  bindBudget(d, plans);
  view.querySelectorAll("[data-r]").forEach((b) => b.onclick = () => { route = Number(b.dataset.r); showZf(); });
  bindFilter();
}

function nextStage(r, doneTo, plan, progress) {
  if (!progress) return '<p class="note">尚未取得實戰進度。</p>';
  const stage = r.stages.find(x => x.stage === doneTo + 1);
  if (!stage) return "";
  const step = plan?.stages.find(x => x.stage === stage.stage);
  // 進度檔若指定了這一關的隊伍（next_team.stage 相符），優先於路線計畫
  const own = progress.next_team?.stage === stage.stage ? progress.next_team : null;
  const team = own ? own.cards : plan?.lineups[step?.lineup];
  return `<section class="next-stage">
    <h2>下一關 · ${stage.stage} ${esc(stage.name)}　${stage.star}★</h2>
    <p>${esc(progress.note)}</p>
    ${team ? `<p><b>${esc(own ? "這關用" : step.lineup)}</b> · 淨化 Lv60，設智能施放</p>
      <ol>${team.map(c => { const a = c.split(" "); return `<li>${esc(a[0])}<small>${esc(a.slice(2).join(" "))}</small></li>`; }).join("")}</ol>
      <small>${own ? "" : "沿用路線計畫的出牌順序。"}群雄三線共用血量，開打前確認剩餘血量。</small>` : ""}
  </section>`;
}

function planHtml(p) {
  const last = p.stages[p.stages.length - 1];
  return `<details><summary>路線模擬 · 第 1～${last.stage} 關（舊持卡）</summary>
    <p class="note">原計畫每關 ${p.ns} 場，只沿用同一路線的剩餘血量。標「滿血單關」的列另行試算，未接續前一關。早期計畫未計三線共用血量，結果可能偏高。「勝且無陣亡」是贏而且沒有卡陣亡的比例，低於 ${p.threshold}% 標 ⚠，後續仍要用的卡陣亡時才考慮大退重打（會扣精力）。兵法一律淨化 Lv60。表中勝率都是模擬。${last.stop ? `<b>第 ${last.stage} 關以後：${esc(last.stop)}。</b>` : ""}原計畫剩餘免費全隊恢復 ${p.heal_left} 次，以遊戲畫面為準。</p>
    <div class="sec"><b>陣容</b><ul class="plain">${Object.entries(p.lineups).map(([n, cs]) =>
      `<li><b>${esc(n)}</b>：${esc(cs.join("、"))}</li>`).join("")}</ul></div>
    <div class="scroll-x"><table class="lv"><thead><tr><th>關</th><th>敵將</th><th>陣容</th><th>打法</th><th>勝率</th><th>勝且無陣亡</th><th>可能陣亡</th></tr></thead>
    <tbody>${p.stages.map((s) => `<tr class="${s.clean < p.threshold ? "hard" : ""}"><td class="n">${s.stage}</td><td class="n">${esc(s.enemy)}</td>
      <td class="n">${esc(s.lineup)}</td><td>${s.action.includes("滿血單關") ? '<b class="single">滿血單關</b> ' : ""}${esc(s.action.replace("滿血單關試算", "試算"))}</td><td class="n">${s.win}%</td>
      <td class="n">${s.clean}%${s.clean < p.threshold ? " ⚠" : ""}</td><td>${esc(s.deaths || "—")}</td></tr>`).join("")}</tbody></table></div>
  </details>`;
}

// 闖天關敵陣對照：敵方等級＝關數＋39
const foeLv = (f) => f + 39;
const cls = (r) => (r >= 95 ? "g" : r >= 80 ? "y" : "b");
// 95% 以上能撐到哪一關；掉最多的是哪一段
function dropInfo(fl, rates) {
  if (!fl.length) return "範圍內沒有測試點";
  let i = rates.findIndex((r) => r < 95);
  const safe = i < 0 ? `到第 ${fl[fl.length - 1]} 關（Lv${foeLv(fl[fl.length - 1])}）都有 95% 以上`
    : i === 0 ? `第 ${fl[0]} 關（Lv${foeLv(fl[0])}）就不到 95%`
    : `95% 以上只到第 ${fl[i - 1]} 關（Lv${foeLv(fl[i - 1])}）`;
  if (fl.length === 1) return `僅測第 ${fl[0]} 關（Lv${foeLv(fl[0])}），勝率 ${rates[0]}%`;
  let k = 1;
  for (let j = 2; j < fl.length; j++) if (rates[j - 1] - rates[j] > rates[k - 1] - rates[k]) k = j;
  const d = rates[k - 1] - rates[k];
  return safe + (d >= 10 ? `；掉最兇在第 ${fl[k - 1]}→${fl[k]} 關（Lv${foeLv(fl[k - 1])}→${foeLv(fl[k])}），${rates[k - 1]}% → ${rates[k]}%` : "");
}
const inRange = (x, f) => f >= x.from && f <= x.to;   // 只看這組敵陣會出現的關數
const smTeam = (t) => `<p>兵法 <b>${esc(t.strategy)}</b> Lv60 · <b>第 ${t.gate} 回合</b>起自動放，之後每 3 回合一次</p>
    <ol>${t.team.map((c, i) => `<li><b>${i + 1} ${esc(c.name)}</b><small>${c.star}★ Lv${c.level}</small>${esc(c.ins)}</li>`).join("")}</ol>`;
const smCurve = (x, fl, rates) => `<div class="curve">${fl.map((f, i) => !inRange(x, f) ? "" :
    `<div class="${cls(rates[i])}"><b>${rates[i]}%</b><i style="height:${Math.max(2, rates[i] * 0.6)}px"></i><span>${f} 關<br>Lv${foeLv(f)}</span></div>`).join("")}</div>`;
const smDrop = (x, fl, rates) => dropInfo(fl.filter((f) => inRange(x, f)), rates.filter((_, i) => inRange(x, fl[i])));

function showFoe(d, x) {
  document.getElementById("sm-team").innerHTML = `
    <p class="note">敵方兵法 ${esc(x.enemy_strategy)}，第 5 回合起每 3 回合一次；這組出現在第 ${x.from}～${x.to} 關</p>
    <ol class="foe">${x.enemy.map((c, i) => `<li><b>${i + 1} ${esc(c.name)}</b><small>${esc(c.ins)}</small></li>`).join("")}</ol>
    <h3>我方陣容</h3>${smTeam(x.main)}
    <h3>勝率隨敵方等級</h3>${smCurve(x, d.floors, x.main.rates)}
    <p>${smDrop(x, d.floors, x.main.rates)}</p>
    <details class="alt"><summary><b>第二選擇</b>：${smDrop(x, d.floors, x.alt.rates)}</summary>${smTeam(x.alt)}${smCurve(x, d.floors, x.alt.rates)}</details>`;
}

async function showSm() {
  const [d, m] = await Promise.all([load("levels-smash"), load("smash-matchup")]);
  if (tab !== "sm") return;
  const floors = m.floors.filter(f => m.groups.some(x => inRange(x, f)));
  view.innerHTML = `
    <section class="prep">
      <label><b>敵陣對照</b> · 按主將和前四張選敵陣
        <select id="sm-pick">${m.groups.map((x, i) => `<option value="${i}">${esc(x.name)} ｜ ${esc(x.enemy.slice(0, 4).map((c) => c.name).join("・"))}（${x.from}～${x.to} 關）</option>`).join("")}</select>
      </label>
      <div id="sm-team" aria-live="polite"></div>
      <p class="note">${esc(m.date)} 離線模擬，每格 ${m.samples} 場（誤差最多約 ±4.4）；首次施放只比較第 3～5 回合（第 6 回合實機未驗證）；12/24 換過的八組（童淵 204、孫堅、呂布 302／303、馬岱、左慈 304／307、董卓）主推隊用 12/23 持卡，其餘用 12/18 持卡（左慈多半以 4★、沙摩柯以 Lv67 測，現在已是 5★、Lv70），敵方兵法起始回合已用實戰畫面核對。敵方隱藏卡與銘文會變動。綠色 95% 以上、黃色 80～95%、紅色不到 80%。</p>
    </section>
    <h3 class="sec">全部敵陣總覽 <small>（橫向是關數，格內是主推隊勝率 %；點一列看陣容）</small></h3>
    <div class="scroll-x"><table class="lv heat"><thead><tr><th>主將</th><th>兵法<br><small>首放回合</small></th>${floors.map((f) => `<th>${f}<br><small>Lv${foeLv(f)}</small></th>`).join("")}</tr></thead>
    <tbody>${m.groups.map((x, i) => `<tr data-i="${i}" tabindex="0"><td class="n"><b>${esc(x.name)}</b><br><small>${esc(x.enemy.filter((c) => c.name !== x.name).slice(0, 2).map((c) => c.name).join("・"))}</small></td>
      <td class="n">${esc(x.main.strategy)}<br><small>第 ${x.main.gate} 回合</small></td>${floors.map((f) => inRange(x, f) ? `<td class="n ${cls(x.main.rates[m.floors.indexOf(f)])}">${x.main.rates[m.floors.indexOf(f)]}</td>` : "<td>—</td>").join("")}</tr>`).join("")}</tbody></table></div>
    <p class="note">每一層從該層段的候選敵陣抽一組；「隱藏」是開戰前看不到的卡張數。<b>表中等級是設定檔寫的值，不是實戰等級</b>：大部分寫 70（佔位值），最後兩個層段有幾組寫 220～400。已確認（第 43～79 層實戰）：設定檔寫 70 的卡，實戰等級＝層數＋39；敵方城牆＝3,000×（層數−22）；我方城牆 45,000。12/20 實戰第 89 關為 Lv128、城牆 201,000。更高層仍按公式外推，上限未知。</p>
    <details><summary>實戰紀錄（${d.live.length} 場，最下面是最新的）</summary>
      <div class="scroll-x"><table class="lv"><thead><tr><th>層</th><th>主將</th><th>敵陣 id</th><th>結果</th><th>備註</th></tr></thead>
      <tbody>${d.live.map((x) => `<tr><td class="n">${esc(x["層"])}</td><td class="n">${esc(x["主將"])}</td>
        <td class="n">${esc(x["對應關卡id"])}</td><td class="n">${esc(x["結果"])}</td><td>${esc(x["備註"])}</td></tr>`).join("")}</tbody></table></div>
    </details>
    <div class="filter"><input id="q" placeholder="搜尋卡名或主將" size="18"></div>
    ${d.sections.map((s) => `
      <h3 class="sec">第 ${s.start}～${s.end >= 100000 ? "∞" : s.end} 層 <small>（隱藏 ${s.hide} 張，候選 ${s.lineups.length} 組）</small></h3>
      <div class="scroll-x"><table class="lv"><thead><tr><th>id</th><th>主將</th><th>兵法</th><th>敵卡（名 星★設定檔等級 銘文）</th></tr></thead>
      <tbody>${s.lineups.map((l) => `<tr data-k="${esc(l.name + " " + (l.cards || []).map((c) => c.name).join(" "))}">
        <td class="n">${esc(l.id)}</td><td class="n">${esc(l.name)}${l.note ? `<br><small>${esc(l.note)}</small>` : ""}</td>
        <td class="n">${esc(l.strategy || "")}</td><td>${cardsHtml(l.cards || [])}</td></tr>`).join("")}</tbody></table></div>`).join("")}
    <p class="note">來源：${esc(d.source)}（遊戲安裝包內的設定檔）。</p>`;
  const pick = document.getElementById("sm-pick");
  pick.onchange = () => showFoe(m, m.groups[pick.value]);
  pick.onchange();
  view.querySelectorAll("tr[data-i]").forEach((tr) => {
    const go = () => { pick.value = tr.dataset.i; pick.onchange(); pick.scrollIntoView({ block: "start" }); };
    tr.onclick = go;
    tr.onkeydown = (e) => { if (e.key === "Enter") go(); };
  });
  bindFilter();
}

function bindFilter() {
  const q = document.getElementById("q");
  q.oninput = () => {
    const v = q.value.trim();
    view.querySelectorAll("tr[data-k]").forEach((tr) => {
      tr.style.display = !v || tr.dataset.k.includes(v) ? "" : "none";
    });
  };
}

function show() {
  const ttl = document.getElementById("ttl");
  if (ttl) ttl.textContent = tab === "sm" ? "闖天關" : "亂世爭鋒";
  document.title = `三國又如何｜${tab === "sm" ? "闖天關" : "亂世爭鋒"}`;
  location.hash = tab === "sm" ? "smash" : "zhengfeng";
  const requested = tab;
  view.innerHTML = "<p>載入中…</p>";
  (tab === "sm" ? showSm() : showZf()).catch((e) => {
    if (requested === tab) view.innerHTML = `<p>載入失敗：${esc(e.message)}</p>`;
  });
}
window.addEventListener("hashchange", () => {
  const t = location.hash === "#smash" ? "sm" : "zf";
  if (t !== tab) { tab = t; show(); }
});
show();
