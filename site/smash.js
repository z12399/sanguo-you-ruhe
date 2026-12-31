// 闖天關分頁：先填第幾關，再點敵陣，看我方隊伍。資料全部來自 data/smash-matchup.json 與 data/levels-smash.json，這裡不另抄數字。
// 由 levels.js 呼叫 showSm()；esc、num、load、view、tab 都定義在 levels.js。
"use strict";

const SM = { stage: 0, id: "", q: "" };
const foeLv = (f) => f + 39;                       // 敵方等級＝關數＋39（第 43～162 關實戰確認）
const foeWall = (f) => 3000 * (f - 22);            // 敵方城牆＝3,000×（關數－22）
const smCls = (r) => (r >= 95 ? "hi" : r >= 80 ? "mid" : "lo");
const smIn = (x, f) => f >= x.from && f <= x.to;
const smName = (n) => (n === "呂琦鈴" ? "呂綺玲" : n);   // 設定檔寫「呂琦鈴」，遊戲畫面寫「呂綺玲」，照畫面
const smOpts = (c) => c.name.replace("隨機：", "").split("／");

// 同一關裡同名的敵陣編成 呂布1、呂布2…；沒有數字＝這一關這個主將只有一種陣容。
// key 是「看到就能確定是這一種」的格子（第幾張）：那一格不管隨機抽到誰，別種看得到的牌裡都沒有。
function smKin(d, id, f) {
  const sec = d.sections.find((s) => f >= s.start && f <= s.end), me = sec && sec.lineups.find((l) => l.id === id);
  if (!me) return { no: "", of: 1, key: [], seen: 8 };
  const seen = 8 - Math.min(4, sec.hide);          // 開打前看得到的張數（第 80 關起是前 4 張，117 場實戰截圖都是）
  const all = sec.lineups.filter((l) => l.name === me.name).sort((a, b) => a.id - b.id);
  if (all.length < 2) return { no: "", of: 1, key: [], seen };
  const other = new Set(all.filter((l) => l !== me).flatMap((l) => l.cards.slice(0, seen).flatMap(smOpts)));
  return { no: all.indexOf(me) + 1, of: all.length, seen, key: me.cards.slice(0, seen).flatMap((c, i) => (smOpts(c).some((n) => other.has(n)) ? [] : [i])) };
}
const smTag = (name, k) => esc(smName(name)) + (k.no ? `<em>${k.no}</em>` : "");
const smCard = (x, k) => x.enemy.map((c, i) => (k.key.includes(i) ? `<mark>${esc(c.name)}</mark>` : esc(c.name)));
const smTested = (m, x) => m.floors.map((f, i) => [f, x.main.rates[i]]).filter(([f, r]) => smIn(x, f) && r != null);

// 這一關大約的勝率：兩個測過的關數之間照比例估；超出測過的範圍就用最近的那一關，並且講明。
function smRate(m, x, f) {
  const t = smTested(m, x);
  if (!t.length) return null;
  const last = t[t.length - 1];
  if (f <= t[0][0]) return { r: t[0][1], note: f < t[0][0] ? `這是第 ${t[0][0]} 關的勝率，第 ${f} 關敵人較弱` : "" };
  if (f >= last[0]) return { r: last[1], note: f > last[0] ? `只測到第 ${last[0]} 關，第 ${f} 關會更低` : "" };
  const i = t.findIndex(([a]) => a >= f), [a, p] = t[i - 1], [b, q] = t[i];
  return b === f ? { r: q, note: "" } : { r: p + (q - p) * (f - a) / (b - a), note: `用第 ${a} 和第 ${b} 關的結果估的` };
}
const smVal = (v) => (v.note ? Math.round(v.r) : v.r);
const smPct = (v) => (v.note ? "約 " : "") + smVal(v) + "%";

// 敵方幾級以後勝率開始掉
function smDrop(t) {
  const at = ([f]) => `第 ${f} 關（敵方 ${foeLv(f)} 級）`;
  if (t.length === 1) return `只測了${at(t[0])}。`;
  const i = t.findIndex(([, p]) => p < 95);
  const safe = i < 0 ? `到${at(t[t.length - 1])}都有 95% 以上` : i === 0 ? `${at(t[0])}就不到 95%` : `95% 以上只到${at(t[i - 1])}`;
  let k = 1;
  for (let j = 2; j < t.length; j++) if (t[j - 1][1] - t[j][1] > t[k - 1][1] - t[k][1]) k = j;
  return safe + (t[k - 1][1] - t[k][1] >= 10 ? `；掉最多的是${at(t[k - 1])}到${at(t[k])}，${t[k - 1][1]}% → ${t[k][1]}%` : "") + "。";
}

function smFoes(d, m) {
  const f = SM.stage;
  const list = m.groups.filter((x) => smIn(x, f)).map((x) => ({ x, k: smKin(d, x.id, f) }));
  // 可以打「呂布」或「呂布2」。主將名字符合的排前面，只是隊裡有這張卡的排後面。
  const [, v, no] = SM.q.normalize("NFKC").replace(/\s/g, "").match(/^(.*?)(\d*)$/);
  const lead = ({ x }) => smName(x.name).includes(v);
  const hit = list.filter((y) => (no ? lead(y) && String(y.k.no) === no : lead(y) || y.x.enemy.some((c) => c.name.includes(v))));
  hit.sort((a, b) => lead(b) - lead(a) || smName(a.x.name).localeCompare(smName(b.x.name), "zh-Hant") || a.x.id - b.x.id);
  if (!list.length) return `<p class="none">第 ${f} 關沒有整理我方隊伍，目前有第 40～499 關。敵陣內容在最下面的「設定檔裡的全部敵陣」。</p>`;
  if (!hit.length) return `<p class="none">第 ${f} 關沒有符合「${esc(SM.q.trim())}」的敵陣。</p>`;
  return `<div class="foes">${hit.map(({ x, k }) => {
    const r = smRate(m, x, f);
    return `<button type="button" class="foe${x.id === SM.id ? " on" : ""}" data-id="${esc(x.id)}" data-no="${k.no}" aria-pressed="${x.id === SM.id}">
      ${r ? `<span class="p num ${smCls(smVal(r))}">${smPct(r)}</span>` : ""}<b>${smTag(x.name, k)}</b>
      <small>${smCard(x, k).slice(0, k.seen).join("、")}</small></button>`;
  }).join("")}</div>`;
}

function smFight(d, m) {
  const f = SM.stage, x = m.groups.find((y) => y.id === SM.id && smIn(y, f));
  if (!x) return `<h2>我方隊伍</h2><p class="none">點一組敵陣，這裡會出現隊伍順序、銘文、兵法和勝率。</p>`;
  const r = smRate(m, x, f), t = x.main, k = smKin(d, x.id, f);
  return `<h2>第 ${f} 關 對 ${smTag(x.name, k)}</h2>
    ${k.no ? `<p class="twin">這一關的${esc(smName(x.name))}有 ${k.of} 種陣容。這一種${k.key.map((i) => `第 ${i + 1} 張是 <mark>${esc(smOpts(x.enemy[i]).join("或"))}</mark>`).join("、")}。</p>` : ""}
    <p class="small muted">敵方：${smCard(x, k).join("、")}</p>
    <div class="facts"><span><span class="win num ${smCls(smVal(r))}">${smPct(r)}</span> <span class="small muted">模擬勝率</span></span>
      <span>兵法 <b>${esc(t.strategy)}</b> <span class="small muted">Lv60</span></span><span><b>第 ${t.gate} 回合</b> <span class="small muted">起自動放，之後每 3 回合一次</span></span></div>
    ${r.note ? `<p class="small muted">${esc(r.note)}。</p>` : ""}
    <ol class="team">${Array.from({ length: 8 }, (_, i) => t.team[i]).map((c, i) => c
      ? `<li class="slot"><div class="no"><span>${i + 1}</span><span>${c.star}★ Lv${c.level}</span></div><b>${esc(c.name)}</b><span class="ins">${esc(c.ins)}</span></li>`
      : `<li class="slot empty"><div class="no">${i + 1}</div><span class="small muted">不放</span></li>`).join("")}</ol>
    <h3 class="sub">測過的關數</h3>
    <ul class="rates">${smTested(m, x).map(([a, p]) => `<li>第 ${a} 關<b class="num ${smCls(p)}">${p}%</b></li>`).join("")}</ul>
    <p class="small muted drop">${smDrop(smTested(m, x))}</p>
    <div class="row"><button type="button" class="btn go" data-win>打贏了，看第 ${f + 1} 關</button><button type="button" class="btn back" data-back>換一組敵陣</button></div>
    <details><summary>敵方 8 張的銘文和兵法</summary>
      <p>敵方兵法 ${esc(x.enemy_strategy)}，第 5 回合起，每 3 回合一次。這組出現在第 ${x.from}～${x.to} 關。</p>
      <ul class="lst foe-full">${x.enemy.map((c, i) => `<li>${i + 1} <b>${esc(c.name)}</b> <span class="muted">${esc(c.ins)}</span></li>`).join("")}</ul></details>`;
}

// 全部敵陣總覽：一段一張表，只列這一段測過的關數，手機不用左右捲。
function smOverview(d, m) {
  const S = [];
  for (const x of m.groups) {
    let s = S.find((y) => y.to === x.to);
    if (!s) S.push(s = { to: x.to, from: x.from, g: [] });
    s.from = Math.min(s.from, x.from); s.g.push(x);
  }
  // 橫跨兩段的敵陣（例如第 40～149 關），只要其中一段有同名的就標數字
  const kin = (x) => d.sections.filter((s) => s.start >= x.from && s.end <= x.to).map((s) => smKin(d, x.id, s.start)).sort((a, b) => b.of - a.of)[0];
  for (const s of S) s.g.sort((a, b) => smName(a.name).localeCompare(smName(b.name), "zh-Hant") || a.id - b.id);
  return S.map((s) => {
    const fl = m.floors.filter((f) => s.g.some((x) => smTested(m, x).some(([a]) => a === f)));
    return `<h3 class="sub">第 ${s.from}～${s.to} 關</h3><table class="ov"><thead><tr><th>敵陣</th>${fl.map((f) => `<th>${f}</th>`).join("")}</tr></thead><tbody>${s.g.map((x) => {
      const t = new Map(smTested(m, x)), k = kin(x);
      return `<tr><td><button type="button" class="link" data-go="${esc(x.id)}" data-at="${s.to < 150 ? Math.min(s.to, 140) : 150}">${smTag(x.name, k)}</button><small>${esc((k.no ? k.key.map((i) => x.enemy[i]) : x.enemy.filter((c) => c.name !== smName(x.name))).slice(0, 2).map((c) => c.name).join("・"))}</small></td>${
        fl.map((f) => t.has(f) ? `<td class="${smCls(t.get(f))}">${t.get(f)}</td>` : "<td>—</td>").join("")}</tr>`;
    }).join("")}</tbody></table>`;
  }).join("");
}

function smRaw(d) {
  return `<input class="find" id="q" type="search" placeholder="搜尋卡名或主將" autocomplete="off">
    ${d.sections.map((s) => `<h3 class="sub">第 ${s.start}～${s.end >= 100000 ? "∞" : s.end} 關 <small class="muted">隱藏 ${s.hide} 張，候選 ${s.lineups.length} 組</small></h3>
      <ul class="lst">${s.lineups.map((l) => `<li data-k="${esc(smName(l.name) + smKin(d, l.id, s.start).no + " " + (l.cards || []).map((c) => c.name).join(" "))}"><b>${smTag(l.name, smKin(d, l.id, s.start))}</b> <span class="muted">${esc(l.strategy || "")}${l.note ? "　" + esc(l.note) : ""}</span><br>${
        (l.cards || []).map((c) => `${esc(c.name)} ${c.star}★${c.level} <span class="muted">${esc(c.ins)}</span>`).join("、")}</li>`).join("")}</ul>`).join("")}
    <p class="muted">等級是設定檔寫的值，不是實戰等級。大部分寫 70（佔位值），最後兩段有幾組寫 220～400。來源：${esc(d.source)}（遊戲安裝包內的設定檔）。</p>`;
}

async function showSm() {
  const [d, m] = await Promise.all([load("levels-smash"), load("smash-matchup")]);
  if (tab !== "sm") return;
  if (!SM.stage) {                                  // 第一次打開：接著上次看的關；沒有就接最後一場實戰
    const last = d.live[d.live.length - 1];
    let saved = 0;
    try { saved = Number(localStorage.getItem("smash-stage")); } catch (e) { /* 不能存就算了 */ }
    SM.stage = saved || (last ? Number(last["層"]) + (last["結果"].includes("勝") ? 1 : 0) : 150);
  }
  const hi = m.groups.filter((x) => x.from === 150);
  view.innerHTML = `
    <div class="bar"><h1>闖天關</h1>
      <div class="stage-pick"><label for="sm-stage">第</label><button type="button" class="btn sq" data-step="-1" aria-label="上一關">−</button><input id="sm-stage" type="number" inputmode="numeric" min="1" max="9999"><button type="button" class="btn sq" data-step="1" aria-label="下一關">＋</button><span>關</span></div>
      <span class="small muted num" id="sm-facts"></span></div>
    <div class="cols" id="sm-cols">
      <section class="box foes-box"><h2 id="sm-ask"></h2><p class="small muted">照遊戲畫面上的主將點。名字後面有數字，代表這個主將在這一關有好幾種陣容，看有顏色的牌分辨。</p>
        <input class="find" id="sm-q" type="search" placeholder="打主將或卡名，例如 呂布2" aria-label="搜尋敵陣" autocomplete="off"><div id="sm-foes"></div></section>
      <section class="box fight-box" id="sm-fight" aria-live="polite"></section>
    </div>
    <details><summary>勝率怎麼來的</summary>
      <p>勝率是手機離線模擬，用 ${esc(m.date)} 的持卡，每格 ${m.samples} 場，誤差最多約 ±4.4 個百分點。敵方隱藏卡與銘文會變動。<span class="hi">綠色</span> 95% 以上，<span class="mid">黃色</span> 80～95%，<span class="lo">紅色</span>不到 80%。</p>
      <p>同一個主將在第 149 關以前和第 150 關以後是兩段，各有各的隊。第 150 關起多了 10 組新敵陣，這一段 ${hi.length} 組裡有 ${hi.filter((x) => !d.live.some((l) => Number(l["層"]) >= 150 && l["對應關卡id"] === x.id)).length} 組還沒實打過。12/27 和 12/30 實打第 82～162 關共 117 場，輸 9 場，模擬預期輸 11.9 場，大致相符。</p>
      <p>第 43～162 關實戰確認：敵方等級＝關數＋39，敵方城牆＝3,000×（關數－22），我方城牆 45,000。更高的關照這個公式推，上限未知。</p></details>
    <details><summary>全部敵陣總覽</summary><p class="muted">數字是模擬勝率（%），上面一列是關數。點名字看隊伍。</p>${smOverview(d, m)}</details>
    <details><summary>實戰紀錄（${d.live.length} 場，最新的在上面）</summary><ul class="lst">${[...d.live].reverse().map((x) =>
      `<li><b>第 ${esc(x["層"])} 關 ${esc(x["主將"]).replace(/^[^（]+/, (n) => n + (smKin(d, x["對應關卡id"], Number(x["層"])).no && `<em>${smKin(d, x["對應關卡id"], Number(x["層"])).no}</em>`))} <span class="${x["結果"].includes("勝") ? "hi" : "lo"}">${esc(x["結果"])}</span></b> <span class="muted">${esc(x["備註"])}</span></li>`).join("")}</ul></details>
    <details><summary>設定檔裡的全部敵陣</summary>${smRaw(d)}</details>`;

  const $ = (s) => view.querySelector(s), box = $("#sm-stage"), q = $("#sm-q");
  const paint = () => {
    const f = SM.stage;
    if (!m.groups.some((x) => x.id === SM.id && smIn(x, f))) SM.id = "";
    if (document.activeElement !== box || Number(box.value) !== f) box.value = f;
    $("#sm-facts").textContent = f > 22 ? `敵方 ${foeLv(f)} 級／城牆 ${num(foeWall(f))}` : "";
    $("#sm-ask").textContent = `第 ${f} 關：對面是誰？`;
    $("#sm-foes").innerHTML = smFoes(d, m);
    $("#sm-fight").innerHTML = smFight(d, m);
    $("#sm-cols").classList.toggle("has", !!SM.id);
  };
  const go = (f) => { SM.stage = Math.min(9999, Math.max(1, Math.round(f) || 1)); try { localStorage.setItem("smash-stage", SM.stage); } catch (e) { /* 不能存就算了 */ } paint(); };
  const top = () => { if (matchMedia("(max-width: 1000px)").matches) $(".bar").scrollIntoView({ block: "start" }); };
  const clear = () => { SM.id = ""; SM.q = q.value = ""; };
  box.oninput = () => { if (box.value) go(Number(box.value)); };
  box.onblur = () => { box.value = SM.stage; };
  q.value = SM.q;
  q.oninput = () => { SM.q = q.value; $("#sm-foes").innerHTML = smFoes(d, m); };
  q.onkeydown = (e) => { if (e.key !== "Enter") return;                   // 同名有好幾種時不替他選，要自己看清楚再點（打「呂布2」就會直接開）
    const b = $("#sm-foes .foe"); if (b && (!b.dataset.no || /\d\s*$/.test(q.value.normalize("NFKC")))) b.click(); };
  view.onclick = (e) => {
    const b = e.target.closest("button");
    if (!b || tab !== "sm") return;
    if (b.dataset.step) go(SM.stage + Number(b.dataset.step));
    else if (b.dataset.id) { SM.id = b.dataset.id; paint(); top(); }
    else if ("win" in b.dataset) { clear(); go(SM.stage + 1); top(); }
    else if ("back" in b.dataset) { SM.id = ""; paint(); top(); }
    else if (b.dataset.go) { SM.id = b.dataset.go; if (!m.groups.some((x) => x.id === SM.id && smIn(x, SM.stage) && (SM.stage >= 150) === (Number(b.dataset.at) >= 150))) go(Number(b.dataset.at)); else paint(); $(".bar").scrollIntoView({ block: "start" }); }
  };
  const raw = $("#q");
  raw.oninput = () => { const v = raw.value.trim(); view.querySelectorAll("li[data-k]").forEach((x) => { x.hidden = !!v && !x.dataset.k.includes(v); }); };
  paint();
}
