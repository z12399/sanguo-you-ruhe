// 圖鑑：讀 data/catalog.json（tools/build_catalog_site.py 產生），查卡片技能、銘文、符文、兵法。
"use strict";
(function () {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const num = (n) => Math.round(n).toLocaleString("en-US");
  const KINDS = ["卡片", "銘文", "符文", "兵法"];
  const HINT = { 卡片: "卡名或技能內容，例如 王平、免疫、吸血", 銘文: "銘文名或效果，例如 悟法、復活", 符文: "符文名或效果", 兵法: "兵法名或效果" };
  const CHIPS = {
    卡片: ["全部", "我有的", "魏", "蜀", "吳", "群", "魔王邪神"],
    銘文: ["全部", "六階", "五階", "一～五階", "四階", "七階", "八階"],
    符文: ["全部", "一級", "二級", "三級"],
    兵法: [],
  };
  const CN = ["", "一", "二", "三", "四", "五", "六", "七", "八"];
  const RARE6 = ["劍魂!", "擊破!", "潔淨!", "天雷!", "絕殺!"];
  const state = { kind: "卡片", chip: "全部", data: null, open: null };

  // 數字加粗；{a|b|c} 依星級取值，pick 為 null 時全部列出
  function fmt(text, pick) {
    return esc(text)
      .replace(/\{([^}]*)\}/g, (_, v) => {
        const all = v.split("|");
        return `<strong>${pick == null ? all.join("／") : all[Math.min(pick, all.length - 1)]}</strong>`;
      })
      .replace(/(<strong>.*?<\/strong>)|(\d+(?:\.\d+)?%?)/g, (m, done) => done || `<strong>${m}</strong>`);
  }
  const flat = (t) => (Array.isArray(t) ? t.join(" ") : t);
  const badge = (k) => (k ? `<span class="badge">${esc(k)}</span>` : "");

  function skillHtml(s, star, max) {
    let body;
    if (star === 0 && Array.isArray(s.t)) {          // 各星比較：句型不同就逐星列出，相同的併在一起
      const rows = [];
      s.t.forEach((t, i) => {
        const last = rows[rows.length - 1];
        if (last && last.t === t) last.to = i + 1; else rows.push({ t, from: i + 1, to: i + 1 });
      });
      body = rows.map((r) => `<p><small>${r.from === r.to ? r.from : `${r.from}～${r.to}`}★</small>${r.t ? fmt(r.t) : "沒有這個技能"}</p>`).join("");
    } else if (Array.isArray(s.t)) {
      const t = s.t[star - 1];
      if (!t) return "";
      body = `<p>${fmt(t)}</p>`;
    } else {
      body = `<p>${fmt(s.t, star === 0 ? null : star - 1)}</p>`;
    }
    return `<div class="sk"><h3>${esc(s.n)}</h3>${badge(s.k)}${body}</div>`;
  }

  function cardBody(c, star) {
    if (c.boss) return c.sk.map((s) => skillHtml(s, 1, 1)).join("");
    const btn = [];
    for (let i = 1; i <= c.m; i++) btn.push(`<button data-star="${i}" aria-pressed="${i === star}">${i}★</button>`);
    if (c.m > 1) btn.push(`<button data-star="0" aria-pressed="${star === 0}">各星比較</button>`);
    const at = (lv) => `Lv${lv} 攻擊 <b>${num(c.a[0] + c.a[1] * (lv - 1))}</b>、生命 <b>${num(c.h[0] + c.h[1] * (lv - 1))}</b>`;
    const skin = c.skin ? `<div class="sk"><h3>皮膚：${esc(c.skin.n)}</h3><span class="badge">滿星才能裝</span>
      <p>攻擊 <strong>+${num(c.skin.a)}</strong>、生命 <strong>+${num(c.skin.h)}</strong>，技能變成：</p>
      ${c.skin.sk.map((s) => `<p><b>${esc(s.n)}</b>　${fmt(s.t)}</p>`).join("")}</div>` : "";
    return `<div class="stars">${btn.join("")}</div>${c.sk.map((s) => skillHtml(s, star, c.m)).join("")}${skin}
      <p class="meta">${at(70)}　｜　${at(80)}</p>
      <p class="meta">等 <b>${c.p}</b> 回合上場　｜　統率 <b>${c.cost}</b>（三、四階銘文 +1，五、六階 +2）　｜　${c.g}性</p>
      ${c.no ? `<p class="meta">不能裝的銘文：<b>${c.no.map(esc).join("、")}</b></p>` : ""}
      ${c.note ? `<p class="meta">${esc(c.note)}</p>` : ""}
      ${c.own ? `<p class="meta">你有：<b>${ownText(c.own)}</b></p>` : ""}`;
  }

  function ownText(own) {
    const big = own.filter((o) => o[1] >= 50);
    const rest = own.length - big.length;
    const list = big.map(([s, l, i]) => `${s}★${l} ${i === "無" ? "沒銘文" : i}`);
    if (rest) list.push(`${big.length ? "另有 " : ""}${rest} 張 50 級以下`);
    return esc(list.join("、"));
  }
  const best = (c) => (c.own ? c.own[0] : null);      // 已依星級、等級由高到低排好

  function cardRow(c, i) {
    const o = best(c);
    const tag = c.boss ? c.boss : [c.c, c.r && `${c.r} 卡`].filter(Boolean).join("・");
    return `<details class="cd" data-i="${i}"><summary><span><b>${esc(c.n)}</b><span class="tag">${esc(tag)}</span></span>
      <span class="mine">${o ? `${o[0]}★${o[1]}` : ""}</span>
      <span class="names">${esc(c.sk.map((s) => s.n).join("、"))}</span></summary><div class="body"></div></details>`;
  }

  function fill(el, star) {
    const c = state.data.cards[el.dataset.i];
    const o = best(c);
    el.querySelector(".body").innerHTML = cardBody(c, star ?? (o ? o[0] : c.m));
  }

  function match(r, q) {
    if (!q) return true;
    const names = [r.n, r.s];
    const texts = (r.sk || []).concat(r.skin ? r.skin.sk : []).map((s) => s.n + flat(s.t));
    return names.concat(texts, r.t ? flat(r.t) : "").some((x) => x && x.toLowerCase().includes(q));
  }

  function itemRow(r, extra) {
    return `<div class="it"><h3>${esc(r.n)}</h3>${badge(r.k)}<p>${fmt(r.t)}</p>${extra || ""}</div>`;
  }

  function renderCards(q) {
    const list = state.data.cards.map((c, i) => [c, i]).filter(([c]) => match(c, q) && (
      state.chip === "全部" || (state.chip === "我有的" ? c.own : state.chip === "魔王邪神" ? c.boss : c.c === state.chip && !c.boss)));
    // 卡名符合的排前面
    if (q) list.sort((a, b) => (hit(b[0], q) - hit(a[0], q)) || a[1] - b[1]);
    $("list").innerHTML = `<p class="count">${list.length} 張${state.chip === "我有的" ? "，右邊是你最高星的那張" : ""}</p>` + list.map(([c, i]) => cardRow(c, i)).join("");
    const all = $("list").querySelectorAll(".cd");
    if (q && all.length && (all.length <= 2 || hit(list[0][0], q) === 2)) { fill(all[0]); all[0].open = true; }
  }
  const hit = (c, q) => (c.n === q || c.s === q ? 2 : c.n.includes(q) || (c.s || "").includes(q) ? 1 : 0);

  function renderIns(q) {
    const who = {};
    state.data.cards.forEach((c) => (c.own || []).forEach(([s, l, i]) => {
      if (l >= 50) (who[i.replace(/\d$/, "")] ||= []).push(c.n);
    }));
    const groups = [
      ["六階", "名字後面有 !。卡要進化 5 才能裝。", (r) => r.tier === 6],
      ["五階", "只有五階的銘文。", (r) => r.tier === 5 && !r.lv],
      ["一～五階", "同一種有五個等級，數字依序是一到五階。", (r) => r.lv],
      ["四階", "", (r) => r.tier === 4],
      ["七階", "名字後面有 #。平常拿不到，兌換商店偶爾出現自選箱。", (r) => r.tier === 7],
      ["八階", "名字後面有 *。目前拿不到。", (r) => r.tier === 8],
    ];
    let n = 0;
    const html = groups.filter((g) => state.chip === "全部" || g[0] === state.chip).map(([name, note, test]) => {
      const rows = state.data.ins.filter((r) => test(r) && match(r, q));
      n += rows.length;
      if (!rows.length) return "";
      return `<h2>${name}</h2>${note ? `<p class="gh">${note}</p>` : ""}` + rows.map((r) => {
        const on = who[r.n] ? `裝在：<b>${[...new Set(who[r.n])].map(esc).join("、")}</b>` : "";
        const bag = r.bag ? `背包 <b>${r.bag}</b> 顆` : "";
        const no = RARE6.includes(r.n) ? "目前拿不到" : "";
        const m = [on, bag, no].filter(Boolean).join("　｜　");
        return itemRow(r, m && `<p class="meta">${m}</p>`);
      }).join("");
    }).join("");
    $("list").innerHTML = html || none();
  }

  function renderRunes(q) {
    const NOTE = { 1: "卡要滿星、進化 6。", 2: "卡要滿星、進化 7。", 3: "裝備條件還沒查到。" };
    const html = [1, 2, 3].filter((t) => state.chip === "全部" || state.chip === `${CN[t]}級`).map((t) => {
      const rows = state.data.runes.filter((r) => r.tier === t && match(r, q));
      return rows.length ? `<h2>${CN[t]}級</h2><p class="gh">${NOTE[t]}</p>` + rows.map((r) => itemRow(r)).join("") : "";
    }).join("");
    $("list").innerHTML = `<p class="count">符文是銘文以外的另一格，不佔銘文。</p>` + (html || none());
  }

  function renderStrategies(q) {
    const say = (s, lv) => fmt(s.t.replace("%d", num(s.v[lv - 1])).replace(/(\d),(\d)/g, "$1$2"));
    const rows = state.data.strategies.filter((s) => match(s, q));
    $("list").innerHTML = rows.map((s) => `<div class="it"><h3>${esc(s.n)}</h3><span class="badge${s.lv === 60 ? " ok" : ""}">你 Lv${s.lv}</span>
      <p>${say(s, s.lv)}</p>${s.lv < 60 ? `<p class="meta">升到 Lv60：${say(s, 60)}</p>` : ""}</div>`).join("") || none();
  }
  const none = () => `<p class="count">找不到，換個字試試。</p>`;

  function render() {
    const q = $("q").value.trim().toLowerCase();
    $("kinds").innerHTML = KINDS.map((k) => `<a href="#${k}"${k === state.kind ? ' aria-current="page"' : ""}>${k}</a>`).join("");
    $("q").placeholder = HINT[state.kind];
    $("chips").innerHTML = CHIPS[state.kind].map((c) => `<button data-c="${c}" aria-pressed="${c === state.chip}">${c}</button>`).join("");
    ({ 卡片: renderCards, 銘文: renderIns, 符文: renderRunes, 兵法: renderStrategies })[state.kind](q);
  }

  // #銘文 切分類；#王平 直接開那張卡
  function route() {
    const h = decodeURIComponent(location.hash.slice(1));
    state.chip = "全部";
    if (!h || KINDS.includes(h)) {
      state.kind = h || "卡片";
      $("q").value = "";
    } else {
      state.kind = "卡片";
      $("q").value = h;
    }
    render();
  }

  $("q").addEventListener("input", render);
  $("chips").addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (b) { state.chip = b.dataset.c; render(); }
  });
  $("list").addEventListener("toggle", (e) => {
    const el = e.target;
    if (el.classList?.contains("cd") && el.open && !el.querySelector(".body").innerHTML) fill(el);
  }, true);
  $("list").addEventListener("click", (e) => {
    const b = e.target.closest(".stars button");
    if (b) fill(b.closest(".cd"), Number(b.dataset.star));
  });
  window.addEventListener("hashchange", () => {
    route();
    document.querySelector(".picker").scrollIntoView();
  });

  fetch("data/catalog.json", { cache: "no-cache" }).then((r) => {
    if (!r.ok) throw new Error(r.status);
    return r.json();
  }).then((d) => {
    state.data = d;
    const md = (s) => s.slice(5).replace("-", "/");
    $("stamp").textContent = `${md(d.version)} 版遊戲資料；你的卡 ${md(d.roster)}`;
    $("foot").textContent = `文字與數值來自遊戲設定檔（簡體轉繁體），不是實測。「不能裝的銘文」由遊戲本身的判斷程式算出，以滿星為準，自己國家和性別的緣沒列。背包銘文與兵法等級是 ${md(d.bag)} 的紀錄。`;
    route();
  }).catch(() => { $("list").innerHTML = `<p class="count">資料載入失敗，重新整理試試。</p>`; });
})();
